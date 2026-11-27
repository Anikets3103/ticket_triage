
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env", override=True)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API KEY NOT FOUND")
    exit()

print("API key loaded successfully!")
print("Key length:", len(api_key))

try:
    client = genai.Client(api_key=api_key)

    print("Sending request to Gemini...")

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Reply with only: Gemini connection successful"
    )

    print("SUCCESS!")
    print(response.text)

except Exception as e:
    print("CONNECTION FAILED")
    print(type(e).__name__)
    print(e)
