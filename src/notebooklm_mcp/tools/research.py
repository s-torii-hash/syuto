"""Structured research tools for document creation assistance."""

from .query import query_notebook


async def get_summary(notebook_url: str) -> str:
    """Get a structured overview of all content in a notebook."""
    question = (
        "このノートブック内の資料全体について、以下の形式で日本語で答えてください：\n"
        "1. 主なトピック・テーマ（箇条書き）\n"
        "2. 各資料の概要（タイトルと2〜3文の要約）\n"
        "3. 資料全体を通じた重要なキーワード・概念"
    )
    return await query_notebook(notebook_url, question)


async def research(notebook_url: str, questions: list[str]) -> dict[str, str]:
    """
    Ask multiple targeted questions sequentially and return a mapping of
    question → answer. Use this to gather specific information needed for
    document creation without loading full PDFs into context.
    """
    results = {}
    for q in questions:
        results[q] = await query_notebook(notebook_url, q)
    return results


async def extract_section(notebook_url: str, topic: str) -> str:
    """Extract all information related to a specific topic from the notebook."""
    question = (
        f"「{topic}」に関して資料に書かれていることをすべて、"
        "できるだけ詳しく日本語でまとめてください。"
        "引用元の資料名も併記してください。"
    )
    return await query_notebook(notebook_url, question)


async def draft_outline(notebook_url: str, document_goal: str) -> str:
    """
    Ask NotebookLM to propose a document outline based on available materials
    and the user's stated goal.
    """
    question = (
        f"目的：{document_goal}\n\n"
        "上記の目的で資料を作成するとき、このノートブック内の情報を使って"
        "どのような構成（目次・章立て）が適切か提案してください。"
        "各章にどの資料のどの内容を使うかも示してください。"
    )
    return await query_notebook(notebook_url, question)
