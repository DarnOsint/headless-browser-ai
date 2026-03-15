"""Basic browsing example — launch a browser, navigate, extract content, and screenshot."""

import asyncio

from headless_browser import AIBrowser, ContentExtractor, ScreenshotManager


async def main() -> None:
    async with AIBrowser() as browser:
        page = browser.page
        assert page is not None

        # Navigate
        await browser.goto("https://example.com")
        print(f"Title: {await browser.get_title()}")
        print(f"URL:   {await browser.get_url()}")

        # Extract content
        extractor = ContentExtractor(page)
        text = await extractor.get_text()
        print(f"\nPage text (first 200 chars):\n{text[:200]}")

        links = await extractor.get_links()
        print(f"\nLinks found: {len(links)}")
        for link in links:
            print(f"  - {link.text}: {link.href}")

        structured = await extractor.get_structured_data()
        print(f"\nStructured data: {structured}")

        # Screenshot
        sm = ScreenshotManager(page)
        path = await sm.capture("example_homepage")
        print(f"\nScreenshot saved to: {path}")

        full_path = await sm.full_page("example_full")
        print(f"Full-page screenshot saved to: {full_path}")


if __name__ == "__main__":
    asyncio.run(main())
