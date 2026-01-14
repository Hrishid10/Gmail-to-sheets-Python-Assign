import base64
from bs4 import BeautifulSoup
from email.utils import parsedate_to_datetime


def get_header(headers, name):
    for h in headers:
        if h.get("name", "").lower() == name.lower():
            return h.get("value", "")
    return ""


def extract_body(payload):
    parts = payload.get("parts", [])

    if not parts:
        data = payload.get("body", {}).get("data")
        if data:
            decoded = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
            return decoded.strip()
        return ""

    text_content = ""
    html_content = ""

    for part in parts:
        mime_type = part.get("mimeType", "")
        body_data = part.get("body", {}).get("data")

        if not body_data:
            continue

        decoded = base64.urlsafe_b64decode(body_data).decode("utf-8", errors="ignore")

        if mime_type == "text/plain":
            text_content += decoded
        elif mime_type == "text/html":
            html_content += decoded

    if text_content.strip():
        return text_content.strip()

    if html_content.strip():
        soup = BeautifulSoup(html_content, "html.parser")
        return soup.get_text(separator=" ", strip=True)

    return ""


def parse_email(message):
    payload = message.get("payload", {})
    headers = payload.get("headers", [])

    from_email = get_header(headers, "From")
    subject = get_header(headers, "Subject")
    date_str = get_header(headers, "Date")

    try:
        parsed_date = parsedate_to_datetime(date_str)
        date_final = parsed_date.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        date_final = date_str

    body = extract_body(payload)
    return from_email, subject, date_final, body
