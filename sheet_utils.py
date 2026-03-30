import os.path
import re
import socket
import gspread
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request, AuthorizedSession
from google_auth_oauthlib.flow import InstalledAppFlow
from requests.adapters import HTTPAdapter

from config import (
    GOOGLE_CREDENTIALS_FILE,
    GOOGLE_TOKEN_FILE,
    SHEET_URL,
    WORKSHEET_NAME,
    HEADER_ROW,
    STATUS_COLUMN,
)

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

_status_col_cache = None


class TimeoutAdapter(HTTPAdapter):
    def send(self, *args, **kwargs):
        kwargs.setdefault("timeout", 30)
        return super().send(*args, **kwargs)


def get_google_creds():
    creds = None

    if os.path.exists(GOOGLE_TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(GOOGLE_TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing token...", flush=True)
            creds.refresh(Request())
        else:
            print("Opening browser for Google login...", flush=True)
            flow = InstalledAppFlow.from_client_secrets_file(GOOGLE_CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(GOOGLE_TOKEN_FILE, "w") as f:
            f.write(creds.to_json())
        print("Token saved.", flush=True)

    return creds


def get_sheet():
    socket.setdefaulttimeout(30)
    print("Authenticating with Google...", flush=True)
    creds = get_google_creds()

    print("Connecting to Google Sheets...", flush=True)
    session = AuthorizedSession(creds)
    session.mount("https://", TimeoutAdapter())
    session.mount("http://", TimeoutAdapter())

    client = gspread.Client(auth=creds)
    client.http_client.session = session

    sheet_id = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", SHEET_URL).group(1)
    print("Opening spreadsheet...", flush=True)
    spreadsheet = client.open_by_key(sheet_id)

    print(f"Opening worksheet '{WORKSHEET_NAME}'...", flush=True)
    return spreadsheet.worksheet(WORKSHEET_NAME)


def _slugify(value):
    return "".join(c for c in str(value).strip().lower() if c.isalnum())


def _normalize_headers(headers):
    normalized = []
    counts = {}
    for i, h in enumerate(headers, start=1):
        name = str(h).strip() if h else f"Column {i}"
        count = counts.get(name, 0)
        counts[name] = count + 1
        if count:
            name = f"{name} ({count + 1})"
        normalized.append(name)
    return normalized


def get_value(row, *header_names):
    row_map = {_slugify(k): v for k, v in row.items()}
    for name in header_names:
        val = row_map.get(_slugify(name))
        if val is not None:
            return val
    return ""


def get_rows(sheet):
    values = sheet.get_all_values()
    if not values or len(values) < HEADER_ROW:
        return []

    headers = _normalize_headers(values[HEADER_ROW - 1])
    rows = []
    for row in values[HEADER_ROW:]:
        padded = row + [""] * (len(headers) - len(row))
        record = dict(zip(headers, padded))
        if any(str(v).strip() for v in record.values()):
            rows.append(record)
    return rows


def get_status_col(sheet):
    global _status_col_cache
    if _status_col_cache is not None:
        return _status_col_cache

    headers = _normalize_headers(sheet.row_values(HEADER_ROW))
    header_map = {_slugify(h): h for h in headers if str(h).strip()}
    status_header = header_map.get(_slugify(STATUS_COLUMN))

    if not status_header:
        next_col = len(headers) + 1
        sheet.update_cell(HEADER_ROW, next_col, STATUS_COLUMN)
        _status_col_cache = next_col
    else:
        _status_col_cache = headers.index(status_header) + 1

    return _status_col_cache


def update_status(sheet, row_index, value):
    status_col = get_status_col(sheet)
    sheet.update_cell(row_index, status_col, value)
