
import os
import base64
import json
import urllib.request
import urllib.error
from pathlib import Path
from io import BytesIO

from dotenv import load_dotenv
from PIL import Image


# Load credentials from the project's .env file
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")

MODEL_NAME = "@cf/black-forest-labs/flux-1-schnell"


def generate_image(prompt):
    """
    Generate an image from a text prompt using Cloudflare Workers AI.
    Returns a PIL Image object.
    """

    if not CLOUDFLARE_API_TOKEN or not CLOUDFLARE_ACCOUNT_ID:
        raise ValueError(
            "Cloudflare credentials are missing. Check your .env file."
        )

    if not prompt or not prompt.strip():
        raise ValueError("Please enter an image description.")

    if len(prompt) > 2048:
        raise ValueError("The prompt must be 2048 characters or fewer.")

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{CLOUDFLARE_ACCOUNT_ID}/ai/run/{MODEL_NAME}"
    )

    payload = json.dumps({
        "prompt": prompt.strip()
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        if not result.get("success"):
            raise RuntimeError(
                f"Cloudflare API error: {result.get('errors', result)}"
            )

        image_base64 = result["result"]["image"]
        image_bytes = base64.b64decode(image_base64)

        return Image.open(BytesIO(image_bytes)).copy()

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Cloudflare HTTP error {error.code}: {details}"
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Could not connect to Cloudflare: {error.reason}"
        ) from error
