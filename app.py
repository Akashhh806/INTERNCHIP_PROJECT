import streamlit as st
from login import login
from dashboard import dashboard

# session_state = Streamlit's memory that survives between reruns
# We use it to remember which page the user is currently on
if "page" not in st.session_state:
    st.session_state.page = "login"   # default page when app first opens

if st.session_state.page == "login":
    login()
else:
    dashboard()