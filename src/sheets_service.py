import os
import pickle
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

TOKEN_PATH = os.path.join("credentials", "token_sheets.pickle")
CREDENTIALS_PATH = os.path.join("credentials", "credentials.json")


def get_sheets_service():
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

    return build("sheets", "v4", credentials=creds)


def append_rows(service, spreadsheet_id, sheet_name, rows):
    range_name = f"{sheet_name}!A:D"
    body = {"values": rows}

    service.spreadsheets().values().append(
        spreadsheetId=spreadsheet_id,
        range=range_name,
        valueInputOption="RAW",
        insertDataOption="INSERT_ROWS",
        body=body
    ).execute()
