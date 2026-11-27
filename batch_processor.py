
import pandas as pd
import time
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from ticket_classifier import classify_ticket

# Configuration
INPUT_FILE = Path("data/tickets.csv")
OUTPUT_FILE = Path("output/classified_tickets.csv")

MAX_WORKERS = 5
MAX_RETRIES = 3
CONFIDENCE_THRESHOLD = 0.70

RESULT_COLUMNS = [
    "category",
    "priority",
    "reason",
    "suggested_action",
    "confidence",
    "status",
    "error"
]


def save_results(df):
    """Save results safely to avoid losing completed work."""
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    temp_file = OUTPUT_FILE.with_suffix(".tmp")
    df.to_csv(temp_file, index=False)
    os.replace(temp_file, OUTPUT_FILE)


def process_ticket(index, ticket_text):
    """Classify one ticket with retry handling."""

    for attempt in range(MAX_RETRIES):
        try:
            result = classify_ticket(ticket_text)

            confidence = float(result.get("confidence", 0))

            result["confidence"] = confidence
            result["status"] = (
                "Classified"
                if confidence >= CONFIDENCE_THRESHOLD
                else "Review Required"
            )
            result["error"] = ""

            return index, result

        except Exception as e:
            error_message = str(e)

            if attempt < MAX_RETRIES - 1:
                wait_time = 2 ** attempt
                print(
                    f"Ticket {index + 1}: Retry "
                    f"{attempt + 1}/{MAX_RETRIES} "
                    f"after {wait_time}s"
                )
                time.sleep(wait_time)
            else:
                return index, {
                    "category": "",
                    "priority": "",
                    "reason": "",
                    "suggested_action": "",
                    "confidence": 0,
                    "status": "Failed",
                    "error": error_message
                }


def main():

    if not INPUT_FILE.exists():
        print(f"Input file not found: {INPUT_FILE}")
        return

    df = pd.read_csv(INPUT_FILE)

    required_columns = ["id", "received_at", "customer", "subject", "body"]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        print(f"Missing required columns: {missing}")
        return

    # Resume from previous output if it matches the current input.
    if OUTPUT_FILE.exists():
        previous = pd.read_csv(OUTPUT_FILE)

        if (
            len(previous) == len(df)
            and previous["id"].astype(str).equals(
                df["id"].astype(str)
            )
            and all(col in previous.columns for col in RESULT_COLUMNS)
        ):
            df = previous
            print("Previous results found. Resuming unfinished tickets.")

        else:
            print("Previous output does not match input. Starting fresh.")

    # Create missing result columns.
    for col in RESULT_COLUMNS:
        if col not in df.columns:
            df[col] = ""

    # Only process unfinished or failed tickets.
    completed_statuses = ["Classified", "Review Required"]

    pending_indices = [
        i for i in df.index
        if str(df.at[i, "status"]) not in completed_statuses
    ]

    total = len(df)
    pending = len(pending_indices)

    print("\n========== TICKET PROCESSING ==========")
    print(f"Total tickets: {total}")
    print(f"Already completed: {total - pending}")
    print(f"Remaining: {pending}")
    print(f"Concurrent workers: {MAX_WORKERS}")
    print("=======================================\n")

    if pending == 0:
        print("All tickets are already processed.")
        return

    completed_this_run = 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:

        futures = {}

        for index in pending_indices:

            subject = str(df.at[index, "subject"])
            body = str(df.at[index, "body"])

            ticket_text = (
                f"Subject: {subject}\n"
                f"Description: {body}"
            )

            future = executor.submit(
                process_ticket,
                index,
                ticket_text
            )

            futures[future] = index

        for future in as_completed(futures):

            index, result = future.result()

            for col in RESULT_COLUMNS:
                df.at[index, col] = result.get(col, "")

            completed_this_run += 1

            # Save after every completed ticket.
            save_results(df)

            print(
                f"[{completed_this_run}/{pending}] "
                f"Ticket ID: {df.at[index, 'id']} | "
                f"Status: {result['status']} | "
                f"Category: {result['category']} | "
                f"Priority: {result['priority']}"
            )

    # Final summary
    classified = (df["status"] == "Classified").sum()
    review = (df["status"] == "Review Required").sum()
    failed = (df["status"] == "Failed").sum()

    print("\n========== PROCESSING COMPLETE ==========")
    print(f"Total tickets: {total}")
    print(f"Successfully classified: {classified}")
    print(f"Review required: {review}")
    print(f"Failed: {failed}")
    print(f"\nOutput saved to: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()
