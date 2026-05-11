import streamlit as st
import requests

st.title("Airline Network Copilot")

user_input = st.text_input(
    "Enter a route question",
    "Should AA launch DFW-PVG?"
)

if st.button("Analyze Route"):

    response = requests.post(
        "http://127.0.0.1:8000/chat",
        json={"message": user_input}
    )

    st.json(response.json())