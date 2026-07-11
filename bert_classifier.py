from transformers import pipeline

# Zero-shot-classification = BERT can sort text into categories you define,
# even though it was never specifically trained on YOUR categories.
# This is different from your teacher's "sentiment-analysis" example
# (which only predicts POSITIVE/NEGATIVE) — here we give it our own label list.
classifier_model = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli"   # a strong general-purpose zero-shot model
)

def classify_transaction_line(transaction_line_text, category_labels):
    """
    transaction_line_text = one line from the bank statement, e.g. "01/05 Grocery Store 3326.00"
    category_labels       = your list, e.g. ["Food", "Grocery", "Transport", "Medical", "Electric Bill", "Shopping"]

    Returns the single best-matching category as a string.
    """
    result = classifier_model(transaction_line_text, category_labels)

    # result["labels"] = categories sorted best-match first
    # result["labels"][0] = the top predicted category
    best_matching_category = result["labels"][0]

    return best_matching_category