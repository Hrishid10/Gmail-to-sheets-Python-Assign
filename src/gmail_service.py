import os
import pickle
import time
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]

TOKEN_PATH = os.path.join("credentials", "token_gmail.pickle")
CREDENTIALS_PATH = os.path.join("credentials", "credentials.json")


def get_gmail_service():
    creds = None

    if os.path.exists(TOKEN_PATH):
        with open(TOKEN_PATH, "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0, open_browser=True)

        with open(TOKEN_PATH, "wb") as token:
            pickle.dump(creds, token)

    return build("gmail", "v1", credentials=creds)


def retry_request(func, retries=3, delay=2):
    for attempt in range(retries):
        try:
            return func()
        except HttpError:
            if attempt == retries - 1:
                raise
            time.sleep(delay * (attempt + 1))


def fetch_unread_inbox_emails(service, query):
    results = retry_request(lambda: service.users().messages().list(userId="me", q=query).execute())
    return results.get("messages", [])


def get_email_details(service, msg_id):
    return retry_request(
        lambda: service.users().messages().get(userId="me", id=msg_id, format="full").execute()
    )


def mark_email_as_read(service, msg_id):
    retry_request(
        lambda: service.users().messages().modify(
            userId="me",
            id=msg_id,
            body={"removeLabelIds": ["UNREAD"]}
        ).execute()
    )
