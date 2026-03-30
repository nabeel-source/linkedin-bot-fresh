import sys
print("Python starting", flush=True)

print("Importing playwright...", flush=True)
from playwright.sync_api import sync_playwright
print("Playwright imported OK", flush=True)

print("Importing config...", flush=True)
from config import LINKEDIN_STATE_FILE, MAX_REQUESTS, PAUSE_BETWEEN_PROFILES, HEADER_ROW, STATUS_COLUMN
print("Config imported OK", flush=True)

print("Importing sheet_utils...", flush=True)
from sheet_utils import get_sheet, get_rows, get_value, update_status
print("sheet_utils imported OK", flush=True)

print("Importing linkedin_utils...", flush=True)
from linkedin_utils import pause, build_note, try_click_connect, try_add_note_and_send
print("linkedin_utils imported OK", flush=True)

import os, gspread
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from config import GOOGLE_TOKEN_FILE, GOOGLE_CREDENTIALS_FILE, SHEET_URL, WORKSHEET_NAME

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

print("Loading token.json...", flush=True)
creds = Credentials.from_authorized_user_file(GOOGLE_TOKEN_FILE, SCOPES)
print(f"Creds valid: {creds.valid}, expired: {creds.expired}, has_refresh: {bool(creds.refresh_token)}", flush=True)

if not creds.valid:
    print("Refreshing token...", flush=True)
    creds.refresh(Request())
    print("Token refreshed", flush=True)

print("Authorizing gspread...", flush=True)
client = gspread.authorize(creds)
print("gspread authorized", flush=True)

print("Opening spreadsheet...", flush=True)
spreadsheet = client.open_by_url(SHEET_URL)
print("Spreadsheet opened", flush=True)

print("Opening worksheet...", flush=True)
ws = spreadsheet.worksheet(WORKSHEET_NAME)
print("Worksheet OK:", ws.title, flush=True)
