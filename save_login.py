from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    page.goto("https://www.linkedin.com/login")

    print("Log into LinkedIn in the browser window.")
    input("When fully logged in, press Enter here in the terminal...")

    context.storage_state(path="linkedin_state.json")
    print("Saved login to linkedin_state.json")

    browser.close()