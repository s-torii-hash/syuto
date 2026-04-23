"""NotebookLM MCP server entry point."""

import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

from .browser import get_session
from .tools.notebooks import list_notebooks, create_notebook, get_notebook
from .tools.sources import add_source_url, add_source_text, add_github_file
from .tools.query import query_notebook
from .tools.research import get_summary, research, extract_section, draft_outline

app = Server("notebooklm")


@app.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="notebooklm_list_notebooks",
            description="List all notebooks in your NotebookLM account.",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        types.Tool(
            name="notebooklm_create_notebook",
            description="Create a new notebook in NotebookLM.",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Notebook title"},
                },
                "required": ["title"],
            },
        ),
        types.Tool(
            name="notebooklm_get_notebook",
            description="Get details (title, source count) for a notebook by URL.",
            inputSchema={
                "type": "object",
                "properties": {
                    "notebook_url": {"type": "string", "description": "NotebookLM notebook URL"},
                },
                "required": ["notebook_url"],
            },
        ),
        types.Tool(
            name="notebooklm_add_source_url",
            description="Add a web URL as a source to a NotebookLM notebook.",
            inputSchema={
                "type": "object",
                "properties": {
                    "notebook_url": {"type": "string"},
                    "source_url": {"type": "string", "description": "URL of the web page to add"},
                },
                "required": ["notebook_url", "source_url"],
            },
        ),
        types.Tool(
            name="notebooklm_add_source_text",
            description="Add raw text as a source to a NotebookLM notebook.",
            inputSchema={
                "type": "object",
                "properties": {
                    "notebook_url": {"type": "string"},
                    "title": {"type": "string", "description": "Source title"},
                    "text": {"type": "string", "description": "Text content to add"},
                },
                "required": ["notebook_url", "title", "text"],
            },
        ),
        types.Tool(
            name="notebooklm_add_github_file",
            description=(
                "Add a GitHub file as a source to a NotebookLM notebook. "
                "Accepts github.com/blob/ URLs and converts them to raw content automatically."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "notebook_url": {"type": "string"},
                    "github_url": {
                        "type": "string",
                        "description": "GitHub file URL (blob or raw)",
                    },
                },
                "required": ["notebook_url", "github_url"],
            },
        ),
        types.Tool(
            name="notebooklm_query",
            description="Ask a question to a NotebookLM notebook and get an AI-generated answer.",
            inputSchema={
                "type": "object",
                "properties": {
                    "notebook_url": {"type": "string"},
                    "question": {"type": "string"},
                },
                "required": ["notebook_url", "question"],
            },
        ),
        types.Tool(
            name="notebooklm_get_summary",
            description=(
                "Get a structured overview of all content in a NotebookLM notebook. "
                "Use this first to understand what materials are available before querying details."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "notebook_url": {"type": "string"},
                },
                "required": ["notebook_url"],
            },
        ),
        types.Tool(
            name="notebooklm_research",
            description=(
                "Ask multiple targeted questions to a NotebookLM notebook in one call. "
                "Returns a structured mapping of question → answer. "
                "Use this to efficiently gather specific facts needed for document creation "
                "without loading full PDF content into context."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "notebook_url": {"type": "string"},
                    "questions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of specific questions to ask",
                    },
                },
                "required": ["notebook_url", "questions"],
            },
        ),
        types.Tool(
            name="notebooklm_extract_section",
            description=(
                "Extract all information related to a specific topic from a NotebookLM notebook. "
                "Returns a detailed summary with source attribution."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "notebook_url": {"type": "string"},
                    "topic": {"type": "string", "description": "Topic or keyword to extract"},
                },
                "required": ["notebook_url", "topic"],
            },
        ),
        types.Tool(
            name="notebooklm_draft_outline",
            description=(
                "Ask NotebookLM to propose a document outline (table of contents) based on "
                "the available materials and your stated document goal. "
                "Use this at the start of document creation to plan the structure."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "notebook_url": {"type": "string"},
                    "document_goal": {
                        "type": "string",
                        "description": "What kind of document you want to create and its purpose",
                    },
                },
                "required": ["notebook_url", "document_goal"],
            },
        ),
    ]


@app.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    try:
        if name == "notebooklm_list_notebooks":
            result = await list_notebooks()
            text = "\n".join(
                f"- {nb['title']}: {nb['url']}" for nb in result
            ) or "No notebooks found."

        elif name == "notebooklm_create_notebook":
            result = await create_notebook(arguments["title"])
            text = f"Created notebook '{result['title']}' at {result['url']}"

        elif name == "notebooklm_get_notebook":
            result = await get_notebook(arguments["notebook_url"])
            text = f"Notebook: {result['title']}\nSources: {result['source_count']}\nURL: {result['url']}"

        elif name == "notebooklm_add_source_url":
            result = await add_source_url(arguments["notebook_url"], arguments["source_url"])
            text = f"Added source: {result['source_url']}"

        elif name == "notebooklm_add_source_text":
            result = await add_source_text(
                arguments["notebook_url"], arguments["title"], arguments["text"]
            )
            text = f"Added text source: {result['title']}"

        elif name == "notebooklm_add_github_file":
            result = await add_github_file(arguments["notebook_url"], arguments["github_url"])
            text = f"Added GitHub file as source: {result['source_url']}"

        elif name == "notebooklm_query":
            text = await query_notebook(arguments["notebook_url"], arguments["question"])

        elif name == "notebooklm_get_summary":
            text = await get_summary(arguments["notebook_url"])

        elif name == "notebooklm_research":
            results = await research(arguments["notebook_url"], arguments["questions"])
            text = "\n\n".join(f"Q: {q}\nA: {a}" for q, a in results.items())

        elif name == "notebooklm_extract_section":
            text = await extract_section(arguments["notebook_url"], arguments["topic"])

        elif name == "notebooklm_draft_outline":
            text = await draft_outline(arguments["notebook_url"], arguments["document_goal"])

        else:
            text = f"Unknown tool: {name}"

    except Exception as e:
        text = f"Error: {e}"

    return [types.TextContent(type="text", text=text)]


async def _main() -> None:
    session = await get_session()
    if not await session.is_logged_in():
        await session.interactive_login()
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


def main() -> None:
    asyncio.run(_main())


if __name__ == "__main__":
    main()
