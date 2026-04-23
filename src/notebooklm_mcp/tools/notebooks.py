"""Notebook CRUD operations via NotebookLM web UI."""

from playwright.async_api import Page

from ..browser import get_session
from ..config import settings


async def list_notebooks() -> list[dict]:
    """Return a list of notebooks visible on the NotebookLM home page."""
    session = await get_session()
    page = await session.new_page()
    try:
        await page.goto(settings.notebooklm_url, wait_until="networkidle")
        _assert_logged_in(page)

        cards = await page.query_selector_all("[data-testid='notebook-card'], .notebook-item, article")
        notebooks = []
        for card in cards:
            title_el = await card.query_selector("h3, h2, [class*='title']")
            title = (await title_el.inner_text()).strip() if title_el else "Untitled"
            link_el = await card.query_selector("a[href]")
            href = await link_el.get_attribute("href") if link_el else None
            notebooks.append({"title": title, "url": href})
        return notebooks
    finally:
        await page.close()


async def create_notebook(title: str) -> dict:
    """Create a new notebook and return its URL."""
    session = await get_session()
    page = await session.new_page()
    try:
        await page.goto(settings.notebooklm_url, wait_until="networkidle")
        _assert_logged_in(page)

        # Click "New notebook" button
        new_btn = page.get_by_role("button", name="New notebook").or_(
            page.get_by_text("New notebook")
        )
        await new_btn.first.click()
        await page.wait_for_load_state("networkidle")

        # Set the notebook title if an input appears
        title_input = page.get_by_placeholder("Untitled notebook").or_(
            page.get_by_role("textbox", name="Title")
        )
        if await title_input.count() > 0:
            await title_input.first.fill(title)
            await title_input.first.press("Enter")
            await page.wait_for_timeout(1000)

        notebook_url = page.url
        return {"title": title, "url": notebook_url}
    finally:
        await page.close()


async def get_notebook(notebook_url: str) -> dict:
    """Navigate to a notebook and return its title and source count."""
    session = await get_session()
    page = await session.new_page()
    try:
        await page.goto(notebook_url, wait_until="networkidle")
        _assert_logged_in(page)

        title_el = await page.query_selector("h1, [class*='notebook-title']")
        title = (await title_el.inner_text()).strip() if title_el else "Unknown"
        source_els = await page.query_selector_all("[class*='source-item'], [data-testid='source']")
        return {"title": title, "url": notebook_url, "source_count": len(source_els)}
    finally:
        await page.close()


def _assert_logged_in(page: Page) -> None:
    if "accounts.google.com" in page.url or "signin" in page.url:
        raise RuntimeError(
            "Not logged in to NotebookLM. "
            "Run the server once with NOTEBOOKLM_HEADLESS=false to complete login."
        )
