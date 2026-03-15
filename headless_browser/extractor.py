"""ContentExtractor — extract text, links, tables, and structured data from pages."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from playwright.async_api import Page

logger = logging.getLogger(__name__)


@dataclass
class LinkInfo:
    """Represents a hyperlink extracted from a page."""
    text: str
    href: str


@dataclass
class TableData:
    """Represents a table extracted from a page."""
    headers: List[str] = field(default_factory=list)
    rows: List[List[str]] = field(default_factory=list)


class ContentExtractor:
    """Extract structured content from a Playwright page.

    Provides helpers for pulling text, links, tables, and arbitrary
    structured data from the current DOM.
    """

    def __init__(self, page: Page) -> None:
        self._page = page

    async def get_text(self, selector: Optional[str] = None) -> str:
        """Return visible text content of the page or a specific element."""
        if selector:
            element = await self._page.query_selector(selector)
            if element is None:
                return ""
            return (await element.inner_text()).strip()
        return (await self._page.inner_text("body")).strip()

    async def get_links(self, selector: str = "a[href]") -> List[LinkInfo]:
        """Return all links matching *selector* as ``LinkInfo`` objects."""
        elements = await self._page.query_selector_all(selector)
        links: List[LinkInfo] = []
        for el in elements:
            text = ((await el.inner_text()) or "").strip()
            href = (await el.get_attribute("href")) or ""
            links.append(LinkInfo(text=text, href=href))
        logger.info("Extracted %d links", len(links))
        return links

    async def get_tables(self, selector: str = "table") -> List[TableData]:
        """Extract all HTML tables on the page as ``TableData`` objects."""
        tables: List[TableData] = []
        table_elements = await self._page.query_selector_all(selector)
        for table_el in table_elements:
            td = TableData()

            # Headers
            header_cells = await table_el.query_selector_all("thead th, thead td")
            if header_cells:
                td.headers = [
                    ((await cell.inner_text()) or "").strip()
                    for cell in header_cells
                ]

            # Rows
            row_elements = await table_el.query_selector_all("tbody tr")
            if not row_elements:
                row_elements = await table_el.query_selector_all("tr")
            for row_el in row_elements:
                cells = await row_el.query_selector_all("td")
                if cells:
                    td.rows.append([
                        ((await c.inner_text()) or "").strip()
                        for c in cells
                    ])

            tables.append(td)
        logger.info("Extracted %d tables", len(tables))
        return tables

    async def get_structured_data(self) -> Dict[str, Any]:
        """Extract structured metadata from the page.

        Collects:
        - ``title`` — page title
        - ``meta_description`` — meta description
        - ``og`` — Open Graph tags
        - ``headings`` — all h1-h6 text
        - ``link_count`` — number of links
        - ``image_count`` — number of images
        """
        data: Dict[str, Any] = {}

        data["url"] = self._page.url
        data["title"] = await self._page.title()

        # Meta description
        desc_el = await self._page.query_selector('meta[name="description"]')
        data["meta_description"] = (await desc_el.get_attribute("content") if desc_el else None) or ""

        # Open Graph tags
        og_tags: Dict[str, str] = {}
        og_elements = await self._page.query_selector_all('meta[property^="og:"]')
        for el in og_elements:
            prop = (await el.get_attribute("property")) or ""
            content = (await el.get_attribute("content")) or ""
            og_tags[prop] = content
        data["og"] = og_tags

        # Headings
        headings: List[Dict[str, str]] = []
        for level in range(1, 7):
            elements = await self._page.query_selector_all(f"h{level}")
            for el in elements:
                text = ((await el.inner_text()) or "").strip()
                if text:
                    headings.append({"level": f"h{level}", "text": text})
        data["headings"] = headings

        # Counts
        data["link_count"] = len(await self._page.query_selector_all("a[href]"))
        data["image_count"] = len(await self._page.query_selector_all("img"))

        logger.info("Extracted structured data for %s", data["url"])
        return data

    async def get_meta_tags(self) -> Dict[str, str]:
        """Return all ``<meta>`` tag name/content pairs."""
        meta: Dict[str, str] = {}
        elements = await self._page.query_selector_all("meta[name]")
        for el in elements:
            name = (await el.get_attribute("name")) or ""
            content = (await el.get_attribute("content")) or ""
            if name:
                meta[name] = content
        return meta
