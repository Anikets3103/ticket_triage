
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Load API configuration
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


def classify_ticket(ticket):

    prompt = f"""
    You are an AI customer support ticket triage system.

    Analyze the following customer support ticket.

    TICKET:
    {ticket}

    Classify the ticket using these categories:
    - Payment Issue
    - Technical Issue
    - Account Issue
    - Order and Delivery
    - Refund and Return
    - Cancellation
    - Other

    Assign one priority:
    - Low
    - Medium
    - High
    - Critical

    Priority guidelines:
    Low: General queries or minor inconvenience.
    Medium: Normal customer problems.
    High: Significant service disruption or urgent financial issues.
    Critical: Severe widespread outage, security incident,
    or immediate serious customer impact.

    Return ONLY valid JSON in this exact structure:

    {{
        "category": "Category",
        "priority": "Priority",
        "reason": "Explanation",
        "suggested_action": "Recommended action",
        "confidence": 0.95
    }}

    Confidence must be a number between 0 and 1.
    Do not invent facts that are not present in the ticket.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    result = json.loads(response.text)

    required_fields = [
        "category",
        "priority",
        "reason",
        "suggested_action",
        "confidence"
    ]

    for field in required_fields:
        if field not in result:
            raise ValueError(f"Missing field: {field}")

    if result["category"] not in [
        "Payment Issue", "Technical Issue", "Account Issue",
        "Order and Delivery", "Refund and Return",
        "Cancellation", "Other"
    ]:
        raise ValueError("Invalid category returned")

    if result["priority"] not in [
        "Low", "Medium", "High", "Critical"
    ]:
        raise ValueError("Invalid priority returned")

    confidence = result["confidence"]

    if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
        raise ValueError("Invalid confidence score")

    return result


# Test the classifier
if __name__ == "__main__":

    sample_ticket = (
        "Payment deducted from my bank account, "
        "but my order is still not confirmed."
    )

    print("\nProcessing support ticket...\n")

    try:
        result = classify_ticket(sample_ticket)

        print("========== TICKET ANALYSIS ==========")
        print(json.dumps(result, indent=4))
        print("=====================================")

    except Exception as e:
        print("Classification failed:", e)
