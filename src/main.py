import json
import os
from datetime import datetime

from config import SPREADSHEET_ID, SHEET_NAME, GMAIL_QUERY, STATE_FILE, SUBJECT_KEYWORD_FILTER
from src.gmail_service import (
    get_gmail_service,
    fetch_unread_inbox_emails,
    get_email_details,
    mark_email_as_read,
)
from src.sheets_service import get_sheets_service, append_rows
from src.email_parser import parse_email


MAX_CELL_CHARS = 45000 


def log(msg):
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}")


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"processed_ids": []}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def main():
    log("Starting Gmail → Sheets Automation...")

    state = load_state()
    processed_ids = set(state.get("processed_ids", []))

    gmail_service = get_gmail_service()
    sheets_service = get_sheets_service()

    messages = fetch_unread_inbox_emails(gmail_service, GMAIL_QUERY)

    if not messages:
        log("No unread inbox emails found.")
        return

    messages = messages[:10]

    log(f"Found {len(messages)} unread email(s).")

    new_rows = []
    newly_processed = []

    for m in messages:
        msg_id = m["id"]

        if msg_id in processed_ids:
            continue

        full_msg = get_email_details(gmail_service, msg_id)
        from_email, subject, date_final, body = parse_email(full_msg)

        if SUBJECT_KEYWORD_FILTER:
            if SUBJECT_KEYWORD_FILTER.lower() not in subject.lower():
                log(f"Skipping email (subject filter mismatch): {subject}")
                mark_email_as_read(gmail_service, msg_id)
                processed_ids.add(msg_id)
                newly_processed.append(msg_id)
                continue

        if len(body) > MAX_CELL_CHARS:
            body = body[:MAX_CELL_CHARS] + "\n...[TRUNCATED]"

        new_rows.append([from_email, subject, date_final, body])
        newly_processed.append(msg_id)

        mark_email_as_read(gmail_service, msg_id)

    if new_rows:
        append_rows(sheets_service, SPREADSHEET_ID, SHEET_NAME, new_rows)
        log(f"Appended {len(new_rows)} row(s) to Google Sheet.")
    else:
        log("No new emails to append.")

    processed_ids.update(newly_processed)
    state["processed_ids"] = list(processed_ids)
    save_state(state)

    log("Completed successfully.")


if __name__ == "__main__":
    main()
