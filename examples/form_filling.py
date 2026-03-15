"""Form filling example — automate form interactions with natural language selectors."""

import asyncio

from headless_browser import AIBrowser, Navigator, ScreenshotManager


async def main() -> None:
    async with AIBrowser() as browser:
        page = browser.page
        assert page is not None
        nav = Navigator(page)
        sm = ScreenshotManager(page)

        # Navigate to a sample form page
        await browser.goto("https://httpbin.org/forms/post")
        print(f"Page: {await browser.get_title()}")

        # Fill form fields using natural language
        await nav.fill("Customer name", "Jane Doe")
        await nav.fill("Telephone", "555-1234")
        await nav.fill("E-mail address", "jane@example.com")
        await nav.fill("Size", "large")

        # Take a screenshot of the filled form
        await sm.capture("form_filled")
        print("Form filled and screenshot taken.")

        # Submit the form
        await nav.click("Submit order")
        print(f"Submitted! New URL: {await browser.get_url()}")

        # Capture result
        await sm.capture("form_result")
        print("Result screenshot taken.")


if __name__ == "__main__":
    asyncio.run(main())
