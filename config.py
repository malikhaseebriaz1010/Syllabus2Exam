# config.py
# Settings that are used by all the other files.
# Change the university name, model or character limit here.

import os
import streamlit as st
from dotenv import load_dotenv

UNIVERSITY = "University of South Asia"
DEPARTMENT = "Department of Computer Science"
MODEL_NAME = "gemini-3.5-flash-lite"
MAX_CHARS = 60000

# Tuple: the order of the sections on the paper
FORMAT_ORDER = ("MCQs", "Short Questions", "Long Questions")

# Dictionary: details of each question format
FORMAT_INFO = {
    "MCQs": {"key": "mcq", "count": 10, "marks": 1, "title": "Multiple Choice Questions"},
    "Short Questions": {"key": "short", "count": 5, "marks": 2, "title": "Short Questions"},
    "Long Questions": {"key": "long", "count": 3, "marks": 5, "title": "Long Questions"},
}

# List: choices of the difficulty menu
DIFFICULTY_LIST = [
    "Easy (Beginner)",
    "Medium (Standard)",
    "Hard (Analytical & Coding)",
    "Mixed (Balanced)",
]


def get_api_key():
    # The key is read on the server only. It is never put in the web page.
    key = ""

    # 1. When the app is deployed, the key is saved in Streamlit Secrets
    # (try/except is needed because st.secrets gives an error if there are no secrets)
    try:
        key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        key = ""

    # 2. On your own computer, the key is read from the .env file
    if key == "":
        load_dotenv()
        key = os.getenv("GEMINI_API_KEY", "")

    # The example text in .env.example is not a real key
    if key == "your_api_key_here":
        key = ""

    return key.strip()
