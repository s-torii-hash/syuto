"""Playwright browser session manager with Google login persistence."""

import json
import os
from contextlib import asynccontextmanager
from pathlib import Path

from playwright.async_api import async_playwright, Browser, BrowserContext, Page

from .config import settings


class BrowserSession:
    def __init__(self) -> None:
        self._playwright = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._session_path = Path(settings.session_file).expanduser()

    async def start(self) -> None:
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=settings.headless
        )
        storage_state = None
        if self._session_path.exists():
            storage_state = str(self._session_path)

        self._context = await self._browser.new_context(
            storage_state=storage_state,
            viewport={"width": 1280, "height": 800},
        )
        self._context.set_default_timeout(settings.timeout_ms)

    async def stop(self) -> None:
        if self._context:
            await self._save_session()
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def _save_session(self) -> None:
        self._session_path.parent.mkdir(parents=True, exist_ok=True)
        storage = await self._context.storage_state()
        self._session_path.write_text(json.dumps(storage))

    async def new_page(self) -> Page:
        return await self._context.new_page()

    async def is_logged_in(self) -> bool:
        page = await self.new_page()
        try:
            await page.goto(settings.notebooklm_url, wait_until="networkidle")
            # NotebookLM redirects to Google login if not authenticated
            return "notebooklm.google.com" in page.url
        finally:
            await page.close()

    async def interactive_login(self) -> None:
        """Open a visible browser for the user to log in manually."""
        visible_browser = await self._playwright.chromium.launch(headless=False)
        context = await visible_browser.new_context()
        page = await context.new_page()
        await page.goto(settings.notebooklm_url)
        print("Please log in to NotebookLM in the browser window.")
        print("Press Enter here when done...")
        input()
        storage = await context.storage_state()
        self._session_path.parent.mkdir(parents=True, exist_ok=True)
        self._session_path.write_text(json.dumps(storage))
        # Reload saved state into the headless context
        await context.close()
        await visible_browser.close()
        await self._context.close()
        self._context = await self._browser.new_context(
            storage_state=str(self._session_path),
            viewport={"width": 1280, "height": 800},
        )
        self._context.set_default_timeout(settings.timeout_ms)


_session: BrowserSession | None = None


async def get_session() -> BrowserSession:
    global _session
    if _session is None:
        _session = BrowserSession()
        await _session.start()
    return _session


@asynccontextmanager
async def session_context():
    s = await get_session()
    try:
        yield s
    finally:
        pass  # session stays alive for reuse across tool calls
