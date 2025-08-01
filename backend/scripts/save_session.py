from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    # Open Pinterest login page
    page.goto("https://www.pinterest.com/login/")
    print("🔐 Please log in to Pinterest in the browser window.")
    print("✅ Once you're fully logged in and can see your feed, come back here and press Enter.")
    input()

    # Save login state to JSON file
    context.storage_state(path="pinterest_state.json")
    print("🎉 Login session saved as pinterest_state.json")

    browser.close()
