
import os
from pathlib import Path
from dotenv import load_dotenv

# Find the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from the project .env file
ENV_FILE = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_FILE)

# Read Groq API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Check whether the API key exists
if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY is missing. Please check your .env file."
    )

# Application information
APP_NAME = "Multimodal AI Assistant"
DEVELOPER_NAME = "Kamlesh Maruti Patil"
