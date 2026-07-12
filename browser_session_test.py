from browser.actions import BrowserActions
import time

browser = BrowserActions()

browser.open_website("https://google.com")

time.sleep(3)

browser.open_website("https://youtube.com")

time.sleep(3)

browser.open_website("https://github.com")

input("Press Enter to close...")

browser.close_browser()