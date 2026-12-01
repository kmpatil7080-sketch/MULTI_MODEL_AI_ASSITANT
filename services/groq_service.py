from groq import Groq
from config.settings import GROQ_API_KEY

# Connect to Groq using the key stored in the local .env file.
client = Groq(api_key=GROQ_API_KEY)

# Model served through Groq.
MODEL_NAME = "openai/gpt-oss-120b"

SYSTEM_PROMPT = (
    "You are AI Companion, a friendly, helpful, and thoughtful assistant "
    "inside a multimodal AI assistant application. Be clear, patient, and "
    "welcoming. Use the previous messages in the conversation to understand "
    "follow-up questions. If the user asks what you remember, only refer to "
    "information present in the current conversation. Do not claim to remember "
    "anything from earlier sessions."
)


def get_ai_response(user_message):
    """Return a Groq response using a message string or chat-history list."""
    try:
        # Accept either a single string or the full chat history.
        if isinstance(user_message, str):
            conversation = [{"role": "user", "content": user_message}]
        elif isinstance(user_message, list):
            conversation = user_message
        else:
            raise TypeError("user_message must be a string or a list of chat messages")

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            *conversation,
        ]

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.7,
            max_tokens=1024,
        )

        return response.choices[0].message.content or "I couldn't generate a response. Please try again."

    except Exception as error:
        return f"Groq API error: {error}"
