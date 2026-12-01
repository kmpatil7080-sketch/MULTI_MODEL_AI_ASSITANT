
import os
from pathlib import Path
from dotenv import load_dotenv
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent

# Load local .env file (for development)
load_dotenv(dotenv_path=BASE_DIR / ".env")


def get_secret(name):
    """Read credentials from Streamlit Cloud Secrets or local environment."""
    try:
        value = st.secrets.get(name)
        if value:
            return str(value)
    except Exception:
        pass

    return os.getenv(name)


GROQ_API_KEY = get_secret("GROQ_API_KEY")
CLOUDFLARE_API_TOKEN = get_secret("CLOUDFLARE_API_TOKEN")
CLOUDFLARE_ACCOUNT_ID = get_secret("CLOUDFLARE_ACCOUNT_ID")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing. Configure it in .env or Streamlit Secrets.")

APP_NAME = "Multimodal AI Assistant"
DEVELOPER_NAME = "Kamlesh Maruti Patil"
