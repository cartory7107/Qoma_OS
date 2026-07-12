from playwright.sync_api import sync_playwright
from pathlib import Path
from datetime import datetime


class Browser:

    def __init__(self):

        self.playwright = None
        self.browser = None
        self.page = None

    def start(self):

        self.playwright = sync_playwright().start()

        self.browser = self.playwright.chromium.launch(
            headless=False
        )

        self.page = self.browser.new_page()

    def open(self, url):

        self.page.goto(url)

    def click(self, selector):

        self.page.locator(selector).first.click()

    def type(self, selector, text):

        self.page.locator(selector).first.fill(text)

    def press(self, key):

        self.page.keyboard.press(key)

    def wait(self, seconds):

        self.page.wait_for_timeout(seconds * 1000)

    def wait_for_selector(self, selector):

        self.page.wait_for_selector(selector)

    def screenshot(self, filename=None):

        folder = Path("screenshots")
        folder.mkdir(exist_ok=True)

        if filename is None:

            filename = datetime.now().strftime("%Y%m%d_%H%M%S") + ".png"

        path = folder / filename

        self.page.screenshot(
            path=str(path),
            full_page=True
        )

        return str(path)

    def get_title(self):

        return self.page.title()

    def get_url(self):

        return self.page.url

    def get_page_text(self):

        return self.page.locator("body").inner_text()

    def get_page_html(self):

        return self.page.content()

    def get_element_text(self, selector):

        locator = self.page.locator(selector)

        if locator.count() == 0:
            return f"No element found: {selector}"

        return locator.first.inner_text()

    def exists(self, selector):

        return self.page.locator(selector).count() > 0

    def close(self):

        if self.browser:
            self.browser.close()

        if self.playwright:
            self.playwright.stop()