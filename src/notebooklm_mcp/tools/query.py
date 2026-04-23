"""Query a NotebookLM notebook via the chat interface."""

from ..browser import get_session


async def query_notebook(notebook_url: str, question: str) -> str:
    """Send a question to a notebook's AI and return the response text."""
    session = await get_session()
    page = await session.new_page()
    try:
        await page.goto(notebook_url, wait_until="networkidle")

        # Find the chat input
        chat_input = page.get_by_role("textbox", name="Ask a question").or_(
            page.get_by_placeholder("Ask a question")
        ).or_(page.get_by_role("textbox"))
        await chat_input.first.click()
        await chat_input.first.fill(question)
        await chat_input.first.press("Enter")

        # Wait for response to appear
        await page.wait_for_timeout(2000)
        # Poll until a new assistant message appears (up to 60s)
        await page.wait_for_function(
            """() => {
                const msgs = document.querySelectorAll(
                    '[class*="response"], [class*="answer"], [data-testid="assistant-message"]'
                );
                return msgs.length > 0 && msgs[msgs.length - 1].innerText.trim().length > 10;
            }""",
            timeout=60000,
        )

        response_els = await page.query_selector_all(
            '[class*="response"], [class*="answer"], [data-testid="assistant-message"]'
        )
        if not response_els:
            return "No response received."
        last = response_els[-1]
        return (await last.inner_text()).strip()
    finally:
        await page.close()
