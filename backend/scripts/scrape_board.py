from playwright.sync_api import sync_playwright
import time
import os
import requests
import uuid
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
os.makedirs(RAW_DIR, exist_ok=True)

def scrape_pinterest_board(board_url, scroll_count=5):
    image_urls = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # Set to True to hide browser
        context = browser.new_context(storage_state="pinterest_state.json")
        page = context.new_page()

        print(f"Opening {board_url}")
        page.goto(board_url)
        page.wait_for_timeout(5000)

        for i in range(scroll_count):
            print(f"Scrolling... ({i+1}/{scroll_count})")
            page.mouse.wheel(0, 3000)
            page.wait_for_timeout(3000)

            # Collect all images
            images = page.query_selector_all("img")
            for img in images:
                src = img.get_attribute("src")
                if src and "pinimg.com" in src and src.endswith(("jpg", "jpeg", "png")):
                    image_urls.add(src)

        browser.close()

    print(f"\nFound {len(image_urls)} image URLs.")
    return list(image_urls)

def save_image_from_url(url, folder=RAW_DIR):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            image_id = str(uuid.uuid4())[:8]
            ext = url.split(".")[-1].split("?")[0]
            if ext.lower() not in ["jpg", "jpeg", "png"]:
                ext = "jpg"
            filename = os.path.join(folder, f"{image_id}.{ext}")
            with open(filename, "wb") as f:
                f.write(response.content)
            print(f"Saved {filename}")
        else:
            print(f"Failed to download: {url}")
    except Exception as e:
        print(f"Error downloading {url}: {e}")

# TEST
if __name__ == "__main__":
    url = "https://ie.pinterest.com/bendipeolu/pins/"  # Replace with any board URL
    urls = scrape_pinterest_board(url)
    for u in urls:
        save_image_from_url(u)
