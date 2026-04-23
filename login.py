"""
NotebookLM ログインスクリプト
実行するとブラウザが開くので Google アカウントでログインしてください。
ログイン完了後、このターミナルで Enter を押すとセッションが保存されます。
"""
import asyncio
from src.notebooklm_mcp.browser import BrowserSession


async def main():
    session = BrowserSession()
    await session.start()
    print("ブラウザが開きます。Google アカウントで NotebookLM にログインしてください。")
    await session.interactive_login()
    print("ログイン情報を保存しました。このウィンドウを閉じて構いません。")
    await session.stop()


if __name__ == "__main__":
    asyncio.run(main())
