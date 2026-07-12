from browser.actions import BrowserActions


def print_result(name, success):

    status = "✅ PASS" if success else "❌ FAIL"

    print(f"{status}  {name}")


def run_browser_tests():

    browser = BrowserActions()

    print("=" * 60)
    print("QOMA OS BROWSER TEST SUITE")
    print("=" * 60)

    try:

        # ------------------------------------------------

        browser.open_url("https://www.google.com")

        print_result("Open Website", True)

        # ------------------------------------------------

        browser.wait_for_selector('textarea[name="q"]')

        print_result("Wait For Selector", True)

        # ------------------------------------------------

        exists = browser.exists('textarea[name="q"]')

        print_result("Search Box Exists", exists)

        # ------------------------------------------------

        browser.type(
            'textarea[name="q"]',
            "Qoma OS"
        )

        browser.press("Enter")

        browser.wait(3)

        print_result("Typing & Search", True)

        # ------------------------------------------------

        title = browser.get_title()

        print_result(
            "Read Title",
            len(title) > 0
        )

        # ------------------------------------------------

        url = browser.get_url()

        print_result(
            "Read URL",
            "google" in url.lower()
        )

        # ------------------------------------------------

        text = browser.get_page_text()

        print_result(
            "Read Page Text",
            len(text) > 100
        )

        # ------------------------------------------------

        screenshot = browser.screenshot()

        print_result(
            "Take Screenshot",
            screenshot is not None
        )

        # ------------------------------------------------

        browser.close_browser()

        print_result(
            "Close Browser",
            True
        )

        print()

        print("=" * 60)
        print("ALL TESTS COMPLETED")
        print("=" * 60)

    except Exception as e:

        print()

        print("=" * 60)

        print("TEST FAILED")

        print("=" * 60)

        print(e)

        browser.close_browser()