from browser.browser import Browser


class BrowserManager:

    def __init__(self):

        self.browser = Browser()
        self.started = False

    def start(self):

        if not self.started:

            self.browser.start()

            self.started = True

    def open_url(self, url):

        self.start()

        self.browser.open(url)

    def click(self, selector):

        self.start()

        self.browser.click(selector)

    def type(self, selector, text):

        self.start()

        self.browser.type(selector, text)

    def press(self, key):

        self.start()

        self.browser.press(key)

    def wait(self, seconds):

        self.start()

        self.browser.wait(seconds)

    def wait_for_selector(self, selector):

        self.start()

        self.browser.wait_for_selector(selector)

    def screenshot(self, filename=None):

        self.start()

        return self.browser.screenshot(filename)

    def get_title(self):

        self.start()

        return self.browser.get_title()

    def get_url(self):

        self.start()

        return self.browser.get_url()

    def get_page_text(self):

        self.start()

        return self.browser.get_page_text()

    def get_page_html(self):

        self.start()

        return self.browser.get_page_html()

    def get_element_text(self, selector):

        self.start()

        return self.browser.get_element_text(selector)

    def exists(self, selector):

        self.start()

        return self.browser.exists(selector)

    def close(self):

        if self.started:

            self.browser.close()

            self.started = False