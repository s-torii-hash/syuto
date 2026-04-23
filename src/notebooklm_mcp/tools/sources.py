"""Source management: add URLs or text to a NotebookLM notebook."""

from ..browser import get_session


async def add_source_url(notebook_url: str, source_url: str) -> dict:
    """Add a URL (web page or GitHub file) as a source to a notebook."""
    session = await get_session()
    page = await session.new_page()
    try:
        await page.goto(notebook_url, wait_until="networkidle")

        # Open the "Add source" panel
        add_btn = page.get_by_role("button", name="Add source").or_(
            page.get_by_text("Add source")
        )
        await add_btn.first.click()
        await page.wait_for_timeout(500)

        # Click "Website" or "Link" option
        link_option = page.get_by_role("button", name="Website").or_(
            page.get_by_text("Website")
        ).or_(page.get_by_text("Link"))
        await link_option.first.click()

        # Fill in the URL
        url_input = page.get_by_role("textbox", name="URL").or_(
            page.get_by_placeholder("https://")
        )
        await url_input.first.fill(source_url)

        # Confirm
        insert_btn = page.get_by_role("button", name="Insert").or_(
            page.get_by_role("button", name="Add")
        )
        await insert_btn.first.click()
        await page.wait_for_timeout(3000)

        return {"status": "added", "source_url": source_url, "notebook_url": notebook_url}
    finally:
        await page.close()


async def add_source_text(notebook_url: str, title: str, text: str) -> dict:
    """Add raw text as a copied-text source to a notebook."""
    session = await get_session()
    page = await session.new_page()
    try:
        await page.goto(notebook_url, wait_until="networkidle")

        add_btn = page.get_by_role("button", name="Add source").or_(
            page.get_by_text("Add source")
        )
        await add_btn.first.click()
        await page.wait_for_timeout(500)

        # Select "Copied text" option
        text_option = page.get_by_text("Copied text").or_(
            page.get_by_role("button", name="Copied text")
        )
        await text_option.first.click()

        # Fill title
        title_input = page.get_by_role("textbox", name="Title").or_(
            page.get_by_placeholder("Title")
        )
        if await title_input.count() > 0:
            await title_input.first.fill(title)

        # Fill text body
        body_input = page.get_by_role("textbox", name="Text").or_(
            page.get_by_placeholder("Paste text here")
        )
        await body_input.first.fill(text)

        insert_btn = page.get_by_role("button", name="Insert").or_(
            page.get_by_role("button", name="Add")
        )
        await insert_btn.first.click()
        await page.wait_for_timeout(3000)

        return {"status": "added", "title": title, "notebook_url": notebook_url}
    finally:
        await page.close()


async def add_github_file(notebook_url: str, github_raw_url: str) -> dict:
    """
    Add a GitHub file as a source by using its raw content URL.
    Converts github.com blob URLs to raw.githubusercontent.com automatically.
    """
    raw_url = _to_raw_url(github_raw_url)
    return await add_source_url(notebook_url, raw_url)


def _to_raw_url(url: str) -> str:
    """Convert a GitHub blob URL to a raw content URL."""
    if "github.com" in url and "/blob/" in url:
        url = url.replace("github.com", "raw.githubusercontent.com")
        url = url.replace("/blob/", "/")
    return url
