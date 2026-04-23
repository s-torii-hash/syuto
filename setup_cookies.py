"""
NotebookLM Cookie セットアップ
ブラウザの DevTools からコピーした cURL コマンドを貼り付けると
Playwright セッションファイルを生成します。
"""
import json
import re
import sys
from pathlib import Path


NOTEBOOKLM_DOMAINS = [
    ".google.com",
    "notebooklm.google.com",
    ".notebooklm.google.com",
]


def parse_curl_cookies(curl_str: str) -> list[dict]:
    patterns = [
        r"-H ['\"]cookie: ([^'\"]+)['\"]",
        r"-H ['\"]Cookie: ([^'\"]+)['\"]",
        r"--header ['\"]cookie: ([^'\"]+)['\"]",
        r"--cookie ['\"]([^'\"]+)['\"]",
    ]
    cookie_str = None
    for pattern in patterns:
        m = re.search(pattern, curl_str, re.IGNORECASE)
        if m:
            cookie_str = m.group(1)
            break

    if not cookie_str:
        print("エラー: cURL コマンドから Cookie が見つかりませんでした。")
        print("DevTools の Network タブでリクエストを右クリック → 'Copy as cURL' を選択してください。")
        sys.exit(1)

    cookies = []
    for part in cookie_str.split("; "):
        part = part.strip()
        if "=" in part:
            name, _, value = part.partition("=")
            cookies.append({
                "name": name.strip(),
                "value": value.strip(),
                "domain": ".google.com",
                "path": "/",
                "expires": -1,
                "httpOnly": False,
                "secure": True,
                "sameSite": "Lax",
            })

    return cookies


def main():
    print("=" * 60)
    print("NotebookLM Cookie セットアップ")
    print("=" * 60)
    print()
    print("手順:")
    print("1. PC のブラウザで https://notebooklm.google.com を開く")
    print("2. F12 で DevTools を開く")
    print("3. Network タブ → ページをリロード")
    print("4. 任意のリクエストを右クリック → 'Copy as cURL'")
    print("5. 以下に貼り付けて Enter を2回押す")
    print()
    print("cURL コマンドを貼り付け（終了は空行 + Enter）:")
    print("-" * 60)

    lines = []
    while True:
        try:
            line = input()
            if line == "" and lines:
                break
            lines.append(line)
        except EOFError:
            break

    curl_str = " ".join(lines)
    cookies = parse_curl_cookies(curl_str)

    session_path = Path.home() / ".notebooklm_session.json"
    storage_state = {"cookies": cookies, "origins": []}
    session_path.write_text(json.dumps(storage_state, ensure_ascii=False, indent=2))

    print()
    print(f"✓ {len(cookies)} 件の Cookie を保存しました: {session_path}")
    print()
    print("次のステップ: Claude Code を再起動すると notebooklm_* ツールが使えます。")


if __name__ == "__main__":
    main()
