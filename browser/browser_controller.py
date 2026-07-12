from playwright.sync_api import sync_playwright


def open_chatgpt():

    with sync_playwright() as p:

        browser = p.chromium.launch(
            channel="chrome",
            headless=False
        )

        page = browser.new_page()

        print("Opening ChatGPT...")

        page.goto("https://chatgpt.com")

        page.wait_for_load_state("networkidle")

        print("ChatGPT Opened!")

        input("Press ENTER to close...")

        browser.close()