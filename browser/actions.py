from browser.manager import BrowserManager


class BrowserActions:

    def __init__(self):

        self.manager = BrowserManager()

    def open_website(self, url):

        self.manager.open_url(url)

    def open_url(self, url):

        self.manager.open_url(url)

    def search_google(self, query):

        self.open_url("https://www.google.com")

        self.manager.wait_for_selector('textarea[name="q"]')

        self.manager.type('textarea[name="q"]', query)

        self.manager.press("Enter")

    def search_youtube(self, query):

        self.open_url("https://www.youtube.com")

        self.manager.wait_for_selector('input[name="search_query"]')

        self.manager.type('input[name="search_query"]', query)

        self.manager.press("Enter")

    def click(self, selector):

        self.manager.click(selector)

    def type(self, selector, text):

        self.manager.type(selector, text)

    def press(self, key):

        self.manager.press(key)

    def wait(self, seconds):

        self.manager.wait(seconds)

    def wait_for_selector(self, selector):

        self.manager.wait_for_selector(selector)

    def exists(self, selector):

        return self.manager.exists(selector)

    def screenshot(self, filename=None):

        return self.manager.screenshot(filename)

    def get_title(self):

        return self.manager.get_title()

    def get_url(self):

        return self.manager.get_url()

    def get_page_text(self):

        return self.manager.get_page_text()

    def get_page_html(self):

        return self.manager.get_page_html()

    def get_element_text(self, selector):

        return self.manager.get_element_text(selector)

    def close_browser(self):

        self.manager.close()