# Installation Guide

## Prerequisites

- Python 3.9 or higher
- pip package manager

## Step 1: Clone the Repository

```bash
git clone https://github.com/DarnOsint/headless-browser-ai.git
cd headless-browser-ai
```

## Step 2: Create a Virtual Environment (Recommended)

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows
```

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 4: Install Playwright Browsers

```bash
playwright install
```

This downloads Chromium, Firefox, and WebKit browser binaries.

To install only Chromium (smaller download):

```bash
playwright install chromium
```

## Step 5: Verify Installation

```python
import asyncio
from headless_browser import AIBrowser

async def verify():
    browser = AIBrowser()
    await browser.launch()
    await browser.goto("https://example.com")
    text = await browser.get_text()
    print("Installation successful!" if "Example Domain" in text else "Something went wrong.")
    await browser.close()

asyncio.run(verify())
```

## Troubleshooting

### Playwright browser installation fails

Install system dependencies (Linux):

```bash
playwright install-deps
```

### Import errors

Make sure you are running from the project root or have installed the package:

```bash
pip install -e .
```

### Permission errors on macOS

If you encounter permission errors, try:

```bash
pip install --user -r requirements.txt
```
