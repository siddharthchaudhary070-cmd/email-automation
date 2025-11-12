from __future__ import print_function
import base64
import os.path
import sys, os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# ensure Python can import other files from this same src/ folder
sys.path.append(os.path.dirname(__file__))
from classifier import classify
from database import init_db, save_email


# This tells Google that we need permission to read/modify Gmail (mark read later)
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]

def get_gmail_service():
    creds = None

    # token.json stores the login session so we don't need to login every time
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    # If there are no valid credentials, log in using browser
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        # Save the session
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)

def _get_body_from_payload(payload):
    """
    Robustly extract a plain text body from the message payload.
    Handles single-part and multi-part emails.
    """
    # direct body
    if payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="ignore")

    # multipart: search for text/plain part
    parts = payload.get("parts", []) or []
    for part in parts:
        mime = part.get("mimeType", "")
        if mime == "text/plain" and part.get("body", {}).get("data"):
            return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="ignore")
        # sometimes nested parts
        if part.get("parts"):
            for sub in part["parts"]:
                if sub.get("mimeType") == "text/plain" and sub.get("body", {}).get("data"):
                    return base64.urlsafe_b64decode(sub["body"]["data"]).decode("utf-8", errors="ignore")
    # fallback empty
    return ""

def read_unread_emails():
    service = get_gmail_service()

    # Get only unread emails from inbox
    results = service.users().messages().list(
        userId="me", labelIds=["INBOX"], q="is:unread", maxResults=50
    ).execute()

    messages = results.get("messages", []) if results else []

    email_list = []

    for msg in messages:
        try:
            msg_data = service.users().messages().get(
                userId="me", id=msg["id"], format="full"
            ).execute()
        except Exception as e:
            # skip problematic message but continue
            print(f"Warning: failed to fetch message {msg.get('id')}: {e}")
            continue

        headers = msg_data.get("payload", {}).get("headers", [])
        subject = ""
        sender = ""

        for h in headers:
            if h.get("name") == "Subject":
                subject = h.get("value", "")
            if h.get("name") == "From":
                sender = h.get("value", "")

        # Robust body extraction
        body = _get_body_from_payload(msg_data.get("payload", {}))

        # classify using your classifier
        result = classify(body or subject)

        email_list.append({
            "id": msg.get("id"),
            "sender": sender,
            "subject": subject,
            "body": body,
            "category": result.get("category"),
            "score": result.get("score")
        })
        save_email(email_list[-1])


    return email_list

if __name__ == "__main__":
    init_db()
    emails = read_unread_emails()
    if not emails:
        print("No unread emails found.")
    for email in emails:
        print(f"From: {email['sender']}")
        print(f"Subject: {email['subject']}")
        print(f"Category: {email['category']} ({email['score']:.2f})")
        print("------")
