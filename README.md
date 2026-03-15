## 💖 Support This Project — Donations Keep It Free!

Built for the developer and AI agent community. If this saved you hours of work, please consider donating:

- **Bitcoin (BTC):** `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`
- **Solana (SOL):** `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

Every contribution keeps this project free and actively maintained. Thank you! 🙏

---

# Headless Browser AI

A production-ready headless browser designed for AI agents with built-in AI vision and natural language selectors. Automate web browsing, scraping, and interaction using plain English instead of fragile CSS selectors.

**Keywords:** headless browser, AI browser, web automation, Playwright, natural language selectors, browser agent, AI web scraping, browser automation, intelligent browsing, autonomous agent

## Features

- **Natural Language Selectors** — Click buttons, fill forms, and navigate pages using plain text descriptions instead of CSS/XPath selectors.
- **AI Vision Integration** — Capture and analyze screenshots for visual understanding of web pages.
- **Browser Pool Management** — Efficiently manage multiple browser instances with automatic health checks and resource cleanup.
- **Session Persistence** — Save and restore cookies and session state across browsing sessions.
- **Structured Data Extraction** — Extract text, links, tables, and structured data from any web page.
- **Screenshot Comparison** — Capture full-page, element-level, and diff-based screenshots.
- **Built on Playwright** — Leverages Playwright's reliability for cross-browser automation (Chromium, Firefox, WebKit).
- **Async-First Design** — Fully asynchronous API built for high-performance AI agent workflows.
- **Pydantic Models** — Type-safe configuration and data models throughout.

## Installation

```bash
pip install -r requirements.txt
playwright install
```

See [INSTALL.md](INSTALL.md) for detailed setup instructions.

## Quick Start

```python
import asyncio
from headless_browser import AIBrowser

async def main():
    browser = AIBrowser()
    await browser.launch()
    await browser.goto("https://example.com")
    text = await browser.get_text()
    print(text)
    await browser.close()

asyncio.run(main())
```

## Usage

### Natural Language Navigation

```python
from headless_browser import Navigator

navigator = Navigator(page)
await navigator.click("Sign In button")
await navigator.fill("Email address", "user@example.com")
await navigator.fill("Password", "secret")
await navigator.click("Submit")
```

### Data Extraction

```python
from headless_browser import ContentExtractor

extractor = ContentExtractor(page)
links = await extractor.get_links()
tables = await extractor.get_tables()
data = await extractor.get_structured_data()
```

### Session Management

```python
from headless_browser import SessionManager

session = SessionManager()
await session.save_cookies(page, "my_session.json")
await session.load_cookies(page, "my_session.json")
```

### Browser Pool

```python
from headless_browser import BrowserPool

pool = BrowserPool(max_instances=5)
browser = await pool.acquire()
# ... do work ...
await pool.release(browser)
```

## Examples

See the [examples/](examples/) directory for complete working examples:

- [`basic_browsing.py`](examples/basic_browsing.py) — Launch a browser, navigate, extract content, and take screenshots.
- [`form_filling.py`](examples/form_filling.py) — Automate form interactions using natural language selectors.

## License

MIT License. See [LICENSE](LICENSE) for details.
