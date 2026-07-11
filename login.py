import streamlit as st
from database import connect

def login():
    st.title("Financial Transaction Analysis")

    username_input = st.text_input("Username")
    password_input = st.text_input("Password", type="password")

    if st.button("Login"):
        database_connection = connect()
        cursor = database_connection.cursor()

        # %s = placeholder, prevents SQL injection (never paste variables directly into the query string)
        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username_input, password_input)
        )

        matched_user_row = cursor.fetchone()   # returns the matching row, or None if no match

        if matched_user_row:
            st.success("Login Successful")
            st.session_state.page = "dashboard"
            st.rerun()   # forces Streamlit to reload the page immediately
                         # without this, the screen stays stuck on login
                         # until some unrelated click triggers a refresh
        else:
            st.error("Invalid Username or Password")