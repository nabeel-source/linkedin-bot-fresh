import time
from config import BASE_NOTE, MAX_NOTE_LENGTH


def pause(sec):
    time.sleep(sec)


def build_note(first_name):
    note = f"Hi {first_name}! {BASE_NOTE}"

    if len(note) > MAX_NOTE_LENGTH:
        allowed = MAX_NOTE_LENGTH - len(f"Hi {first_name}! ")
        trimmed = BASE_NOTE[:allowed].rstrip()
        note = f"Hi {first_name}! {trimmed}"

    return note


def safe_click(locator):
    try:
        locator.scroll_into_view_if_needed()
        pause(0.5)
    except:
        pass

    try:
        locator.click(timeout=5000)
        return True
    except:
        pass

    try:
        locator.click(timeout=5000, force=True)
        return True
    except:
        pass

    try:
        locator.evaluate("(el) => el.click()")
        pause(1)
        return True
    except:
        return False


def get_topcard(page):
    topcard = page.locator("section[componentkey*='Topcard']")
    if topcard.count() > 0:
        print(f"  [debug] topcard found via componentkey")
        return topcard.first

    # Fallback: top section of the profile page
    topcard = page.locator("section.pv-top-card, div.ph5.pb5").first
    if topcard.count() > 0:
        print(f"  [debug] topcard found via fallback selector")
        return topcard

    print("  [debug] topcard NOT found")
    return None


def try_click_direct_connect(topcard):
    # New UI: <a> tag
    connect = topcard.locator("a[aria-label*='Invite'][aria-label*='connect']:visible")
    if connect.count() > 0:
        print("  [debug] direct connect found (a tag)")
        return safe_click(connect.first)

    # Older UI: <button> tag
    connect = topcard.locator("button[aria-label*='Invite'][aria-label*='connect']:visible")
    if connect.count() > 0:
        print("  [debug] direct connect found (button tag)")
        return safe_click(connect.first)

    # Generic Connect button text
    connect = topcard.locator("button:visible:has-text('Connect'), a:visible:has-text('Connect')")
    if connect.count() > 0:
        print("  [debug] direct connect found (text match)")
        return safe_click(connect.first)

    print("  [debug] direct connect NOT found")
    return False


def try_click_more(topcard):
    more = topcard.locator("button[aria-label='More']:visible")
    if more.count() == 0:
        more = topcard.locator("button:visible:has-text('More')")
    if more.count() == 0:
        print("  [debug] More button NOT found")
        return False
    print("  [debug] More button found")
    return safe_click(more.first)


def try_click_connect_inside_more(page):
    connect = page.locator("div[aria-label*='Invite'][aria-label*='connect']:visible")
    if connect.count() > 0:
        print("  [debug] connect inside More found (div)")
        return safe_click(connect.first)

    connect = page.locator("span:visible:has-text('Connect')")
    if connect.count() > 0:
        print("  [debug] connect inside More found (span text)")
        return safe_click(connect.first)

    print("  [debug] connect inside More NOT found")
    return False


def close_any_open_menu(page):
    try:
        page.keyboard.press("Escape")
        pause(1)
    except:
        pass


def try_click_connect(page):
    topcard = get_topcard(page)
    if topcard is None:
        return False

    # 1. Try direct Connect (visible in the topcard)
    if try_click_direct_connect(topcard):
        return True

    # 2. Try More -> Connect (Connect hidden in dropdown)
    if try_click_more(topcard):
        pause(1)
        if try_click_connect_inside_more(page):
            return True
        close_any_open_menu(page)

    return False


def try_add_note_and_send(page, note_text):
    try:
        page.wait_for_selector(
            "button:visible:has-text('Add a note'), div[role='button']:visible:has-text('Add a note')",
            timeout=8000
        )
    except:
        return False, "No Add a note button"

    add_note = page.locator(
        "button:visible:has-text('Add a note'), "
        "div[role='button']:visible:has-text('Add a note')"
    )

    if not safe_click(add_note.first):
        return False, "Could not click Add a note"

    pause(1.5)

    box = page.locator("textarea:visible, div[contenteditable='true']:visible")
    if box.count() == 0:
        return False, "No message box found"

    box.first.fill(note_text)
    pause(1)

    send_btn = page.locator(
        "button:visible:has-text('Send invitation'), "
        "button:visible:has-text('Send')"
    )

    if send_btn.count() == 0:
        return False, "No Send button found"

    if not safe_click(send_btn.first):
        return False, "Could not click Send"

    return True, "Sent"