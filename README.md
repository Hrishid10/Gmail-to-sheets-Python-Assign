# Gmail to Google Sheets Automation (Python)

**Full Name:** Hrishikesh Deshmane  
**Deadline:** 15-01-2026, 9:00 AM  
**Language:** Python 3  
**APIs Used:** Gmail API, Google Sheets API  
**Auth:** OAuth 2.0 (Installed App / Desktop Flow)

## Project Overview
This automation reads **real unread emails** from my **Gmail Inbox** and logs them into a **Google Sheet** as new rows.

Each logged email contains:

| Column | Description |
|--------|------------|
| From   | Sender email address |
| Subject | Email subject |
| Date | Date & time received |
| Content | Plain text email body |

Only **Inbox + Unread** emails are processed  
After processing, emails are marked as **Read**  
Script appends **only new emails** (no duplicates)

## High-Level Architecture Diagram

Gmail (Unread Inbox)
       |
       v
OAuth 2.0 Auth
       |
       v
Fetch Emails (Gmail API)
       |
       v
Parse Email Data
       |
       v
Check state.json (No duplicates)
       |
       v
Append into Google Sheet
       |
       v
Mark emails as Read

## Step-by-Step Setup Instructions (VS Code + Windows)

### 1) Create Google Cloud Project
1. Go to: https://console.cloud.google.com/
2. Create new project (example name: `gmail-to-sheets`)
3. Enable APIs:
   - Gmail API
   - Google Sheets API

### 2) Setup OAuth Consent Screen
1. Go to **Google Auth Platform**
2. Configure OAuth:
   - App Name: `GmailToSheetsLogger`
   - User support email: your Gmail
   - Developer contact: your Gmail

Add Scopes (Data access):
- `https://www.googleapis.com/auth/gmail.modify`
- `https://www.googleapis.com/auth/spreadsheets`

Add Test User (Audience):
- Add your own Gmail ID (example: `hrishid15@gmail.com`)

### 3) Create OAuth Client and Download `credentials.json`
1. Go to **Clients**
2. Create client:
   - Type: **Desktop App**
3. Download JSON
4. Rename to:
   - `credentials.json`
5. Place into:
credentials/credentials.json

### 4) Create Google Sheet
1. Create a Google Sheet
2. Add headers in Row 1:
   - From | Subject | Date | Content
3. Copy Spreadsheet ID from URL:
Example URL:
https://docs.google.com/spreadsheets/d/
14kiDUzCyT5dLlQw_Mi9gcMM9uqaiW4400F_qiaxvgE4/edit

4. Paste Spreadsheet ID in `config.py`

### 5) Setup Python Environment
Open VS Code terminal in project folder and run:

```bash
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.main
Starting Gmail → Sheets Automation...
Found 10 unread email(s).
Appended 10 row(s) to Google Sheet.
Completed successfully.

### OAuth Flow Used (Explanation)
#This project uses OAuth 2.0 Installed App (Desktop) Flow.
#On first run, the script opens a Google login/permission screen
#User grants access to Gmail and Sheets APIs
#Tokens are stored locally for reuse:
#credentials/token_gmail.pickle
#credentials/token_sheets.pickle
#This avoids logging in every time.

### Duplicate Prevention Logic
#Duplicates are prevented using Gmail’s unique message ID.
#Logic:
#Each email has a unique ID from Gmail API
#Script saves processed email IDs in state.json
#Before processing, it checks:
#If ID exists → skip
#If ID does not exist → process & append
#No duplicate rows are inserted even if script runs multiple times.

### ✅ State Persistence Method (Important)
#State is stored in:
#state.json
#Example:
#{
#  "processed_ids": [
#    "18c1f0a2c7xxxx",
#    "18c1f0a2c8xxxx"
#  ]
#}

### Challenge:
#While appending email body to Google Sheets, some emails were very long (newsletters), causing error:
#Your input contains more than the maximum of 50000 characters in a single cell.

### Solution:
#Added a safe limit for email body length in code.
#If email content exceeds 45,000 characters, it is truncated
#This prevents Sheets API errors and ensures logging works smoothly.

### Limitations
#Reads only Inbox + Unread emails (does not scan all labels)
#Very long email bodies are truncated due to Google Sheets cell limits
#Email parsing may vary for some complex MIME/multi-part emails
#State file is local, so syncing between multiple systems is not supported



