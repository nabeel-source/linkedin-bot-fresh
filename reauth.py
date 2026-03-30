import re
import gspread
from google.auth.transport.requests import AuthorizedSession
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"
SHEET_URL = "https://docs.google.com/spreadsheets/d/1IRA6ocBnTMdF4Mh4UEOA0L0KiwbuAW3SkVAm8lKX7SQ/edit?gid=292152976#gid=292152976"
WORKSHEET_NAME = "OpenAI"

print("Starting fresh Google OAuth...", flush=True)
flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
creds = flow.run_local_server(port=0)

with open(TOKEN_FILE, "w") as f:
    f.write(creds.to_json())
print("Token saved.", flush=True)

print("Testing connection...", flush=True)
session = AuthorizedSession(creds)
session.timeout = 30
client = gspread.Client(auth=creds)
client.http_client.session = session

sheet_id = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", SHEET_URL).group(1)
ws = client.open_by_key(sheet_id).worksheet(WORKSHEET_NAME)

print(f"Connected! Worksheet: {ws.title}", flush=True)
print(f"Row count: {len(ws.get_all_values())}", flush=True)
print("All good - run python3 main.py now.", flush=True)
