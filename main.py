from playwright.sync_api import sync_playwright
from config import LINKEDIN_STATE_FILE, MAX_REQUESTS, PAUSE_BETWEEN_PROFILES, STATUS_COLUMN
from sheet_utils import get_sheet, get_rows, get_value, update_status
from linkedin_utils import pause, build_note, try_click_connect, try_add_note_and_send


def main():
    sheet = get_sheet()
    rows = get_rows(sheet)

    print(f"Rows found in sheet: {len(rows)}")
    if rows:
        print(f"Column headers detected: {list(rows[0].keys())}")

    sent = 0

    print("Launching browser...")
    with sync_playwright() as p:
        print("Playwright started")
        browser = p.chromium.launch(headless=False, slow_mo=100)
        print("Browser launched")
        context = browser.new_context(storage_state=LINKEDIN_STATE_FILE)
        print("Context created")
        page = context.new_page()
        print("Page ready")

        for row in rows:
            idx = row["_sheet_row"]
            first_name = str(get_value(row, "First Name", "FirstName", "Last Name", "Name")).strip()
            if not first_name:
                first_name = "there"
            linkedin_url = str(
                get_value(row, "LinkedIn", "Linkedin Url", "LinkedIn URL", "LinkedIn Url", "Profile URL")
            ).strip()
            status = str(get_value(row, STATUS_COLUMN)).strip()

            print(f"\nRow {idx}")
            print("First name:", first_name)
            print("LinkedIn URL:", linkedin_url)
            print("Current status:", status)

            if not linkedin_url:
                print("No LinkedIn URL, skipping")
                continue

            if status.strip().lower() == "sent":
                print("Already sent, skipping")
                continue

            if status.strip().lower() == "pending":
                print("Pending — request already sent, marking as Sent")
                update_status(sheet, idx, "Sent")
                continue

            note_text = build_note(first_name)

            try:
                page.goto(linkedin_url, wait_until="domcontentloaded")
                page.wait_for_selector("section[componentkey*='Topcard']", timeout=15000)

                clicked = try_click_connect(page)

                if not clicked:
                    print("No Connect button found")
                    update_status(sheet, idx, "Skipped - no Connect")
                    continue

                print("Clicked Connect")
                pause(1.5)

                ok, result = try_add_note_and_send(page, note_text)

                if ok:
                    sent += 1
                    print(f"Invitation sent. Total sent: {sent}")
                    update_status(sheet, idx, "Sent")
                    if sent >= MAX_REQUESTS:
                        print("Reached MAX_REQUESTS limit")
                        break
                else:
                    print(result)
                    try:
                        page.keyboard.press("Escape")
                        pause(1)
                    except:
                        pass
                    update_status(sheet, idx, f"Failed - {result}")

                pause(PAUSE_BETWEEN_PROFILES)

            except Exception as e:
                print("Error:", str(e))
                try:
                    page.keyboard.press("Escape")
                    pause(1)
                except:
                    pass
                update_status(sheet, idx, f"Failed - {str(e)[:80]}")

        browser.close()

    print(f"\nDone. Total invitations sent: {sent}")


if __name__ == "__main__":
    main()
