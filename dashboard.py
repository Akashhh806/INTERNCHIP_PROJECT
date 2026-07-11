import streamlit as st
import matplotlib.pyplot as plt
import re                                    # re = "regular expressions", used to search text for numbers
from ocr import extract_text                 # reads text out of the uploaded PDF/image
from bert_classifier import classify_transaction_line   # BERT-based category classifier


def dashboard():

    st.title("Financial Transaction Analysis")

    # Dropdown menu: lets the user pick which type of document they're uploading
    selected_document_type = st.selectbox(
        "Select Document",
        [
            "Payslip",
            "Bank Statement"
        ]
    )

    # File upload box: accepts pdf, jpg, or png
    uploaded_file = st.file_uploader(
        "Upload File",
        type=["pdf", "jpg", "png"]
    )

    if uploaded_file:

        st.success("File Uploaded Successfully")

        # Reads text out of whatever file was uploaded (pdf or image)
        extracted_text = extract_text(uploaded_file)

        # ================= PAYSLIP (UNCHANGED) =================
        if selected_document_type == "Payslip":

            st.subheader("Payslip Analysis")

            # re.search(pattern, text) scans extracted_text and returns the FIRST match, or None
            # Pattern breakdown for r"Basic[^\d]*(\d+\.?\d*)":
            #   Basic        -> literally find the word "Basic"
            #   [^\d]*       -> skip any characters that are NOT digits (spaces, colons, "Salary", etc.)
            #   (\d+\.?\d*)  -> capture a number: one or more digits, optional decimal point, more digits
            basic_salary_match = re.search(r"Basic[^\d]*(\d+\.?\d*)", extracted_text)
            hra_match           = re.search(r"HRA[^\d]*(\d+\.?\d*)", extracted_text)
            tax_match           = re.search(r"Tax[^\d]*(\d+\.?\d*)", extracted_text)

            # match.group(1) = pulls out just the number captured inside the () above
            # "if basic_salary_match else 0" = if the word "Basic" wasn't found in this file at all,
            # use 0 instead of crashing the app
            basic_salary_value = float(basic_salary_match.group(1)) if basic_salary_match else 0
            hra_value           = float(hra_match.group(1)) if hra_match else 0
            tax_value           = float(tax_match.group(1)) if tax_match else 0

            payslip_labels = [
                "Basic Salary",
                "HRA",
                "Tax"
            ]

            payslip_values = [
                basic_salary_value,
                hra_value,
                tax_value
            ]

            # Debug line — shows exactly what numbers were pulled from THIS specific file
            st.write("Extracted payslip values:", dict(zip(payslip_labels, payslip_values)))

            payslip_figure, payslip_axis = plt.subplots(figsize=(6, 6))

            payslip_axis.pie(
                payslip_values,
                labels=payslip_labels,
                autopct="%1.1f%%",
                startangle=90
            )

            payslip_axis.axis("equal")

            st.pyplot(payslip_figure)

        # ================= BANK STATEMENT (FIXED: amount extraction + chart labels) =================
        elif selected_document_type == "Bank Statement":

            st.subheader("Bank Statement Analysis")

            expense_categories = [
                "Food",
                "Grocery",
                "Transport",
                "Medical",
                "Electric Bill",
                "Shopping"
            ]

            # Split the whole extracted text into individual lines.
            # Real bank statements list one transaction per line, e.g.:
            # "01/05/2024   Big Bazaar Purchase   3,326.00"
            all_lines = extracted_text.split("\n")

            # This will hold the running total for each category
            # Example after processing: {"Food": 141.0, "Grocery": 3326.0, ...}
            category_totals = {category_name: 0.0 for category_name in expense_categories}

            # A progress bar so you can see BERT working line by line
            # (zero-shot classification is slower than simple keyword search)
            progress_bar = st.progress(0, text="Classifying transactions with BERT...")
            total_lines = len(all_lines)

            for line_index, line in enumerate(all_lines):

                # Skip blank lines entirely
                if not line.strip():
                    progress_bar.progress((line_index + 1) / total_lines)
                    continue

                # STEP 1: Try to find a properly currency-formatted number first,
                # e.g. "3,326.00" or "141.00" — real amounts almost always have
                # a decimal point with exactly 2 digits after it.
                # Pattern breakdown for r"\d{1,3}(?:,\d{3})*\.\d{2}":
                #   \d{1,3}          -> 1 to 3 digits (start of the number)
                #   (?:,\d{3})*      -> zero or more groups of a comma + exactly 3 digits
                #                       (handles thousand-separators like "3,326" or "1,20,000")
                #   \.\d{2}          -> a decimal point followed by exactly 2 digits (paise/cents)
                decimal_amount_matches = re.findall(r"\d{1,3}(?:,\d{3})*\.\d{2}", line)

                transaction_amount = None

                if decimal_amount_matches:
                    # Take the LAST decimal-formatted number on the line (usually the amount column)
                    # .replace(",", "") removes thousand-separator commas before converting to float
                    transaction_amount = float(decimal_amount_matches[-1].replace(",", ""))
                else:
                    # STEP 2 (fallback): no decimal-formatted number found on this line.
                    # Look for plain whole numbers, but EXCLUDE anything unreasonably large
                    # (100000 or more) since that's almost certainly a reference number,
                    # account number, or transaction ID — not a real single transaction amount.
                    plain_numbers = re.findall(r"\d+", line)
                    plain_numbers = [num for num in plain_numbers if int(num) < 100000]

                    if plain_numbers:
                        transaction_amount = float(plain_numbers[-1])

                # If we still found no valid amount on this line (e.g. it's a header row), skip it
                if transaction_amount is None:
                    progress_bar.progress((line_index + 1) / total_lines)
                    continue

                # Ask BERT which of our 6 categories this line best matches,
                # based on the MEANING of the line, not just exact keyword matches
                predicted_category = classify_transaction_line(line, expense_categories)

                # Add this transaction's amount to the predicted category's running total
                category_totals[predicted_category] += transaction_amount

                progress_bar.progress((line_index + 1) / total_lines)

            progress_bar.empty()  # remove the progress bar once done

            # Pull the totals back out in the same order as expense_categories
            expense_amounts = [category_totals[category_name] for category_name in expense_categories]

            # Debug line — confirms real data is being extracted per upload
            # Check this first: every category should now show a realistic number
            # (hundreds to low thousands) — not millions like before
            st.write("BERT-classified bank statement amounts:", dict(zip(expense_categories, expense_amounts)))

            # Safety check — don't try to draw a pie chart if every value is 0
            if sum(expense_amounts) == 0:
                st.error("BERT could not classify any transactions. Check the raw extracted text below.")
                st.text(extracted_text if extracted_text.strip() else "⚠️ NOTHING WAS EXTRACTED from this file.")
            else:
                # Pie Chart
                st.write("### Expense Distribution (Pie Chart)")

                # Only include categories that actually have a nonzero amount —
                # this prevents empty 0% slices from cramming their labels on top
                # of each other (the "GroceryFoodMedicalBill" overlap you saw before)
                nonzero_labels = [
                    label for label, amount in zip(expense_categories, expense_amounts) if amount > 0
                ]
                nonzero_values = [
                    amount for amount in expense_amounts if amount > 0
                ]

                pie_figure, pie_axis = plt.subplots(figsize=(6, 6))

                pie_axis.pie(
                    nonzero_values,
                    labels=nonzero_labels,
                    autopct="%1.1f%%",
                    startangle=90
                )

                pie_axis.axis("equal")

                st.pyplot(pie_figure)

                # Bar Chart
                st.write("### Expense Distribution (Bar Chart)")

                bar_figure, bar_axis = plt.subplots(figsize=(8, 4))

                bar_axis.bar(expense_categories, expense_amounts)

                bar_axis.set_title("Expenses by Category")
                bar_axis.set_xlabel("Categories")
                bar_axis.set_ylabel("Amount (Rs)")

                plt.xticks(rotation=20)

                st.pyplot(bar_figure)