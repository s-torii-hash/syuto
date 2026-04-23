# NotebookLM 資料作成補助ワークフロー

## 概要

このプロジェクトでは NotebookLM を知識ベースとして使い、大量のPDF資料を
トークン効率よく参照しながら資料作成を行う。PDFを直接読み込まず、
MCP ツール経由で必要な情報だけをクエリする。

## デフォルトノートブック

```
URL: https://notebooklm.google.com/notebook/a7440bc3-ce2e-4ccd-bee6-52ab82725fa9
```

notebook_url を指定しない場合は常にこのURLを使う。
複数ノートブックの一覧は `notebooks.json` を参照。

## 資料作成の標準手順

### Step 1: 概要把握
```
notebooklm_get_summary(notebook_url)
```
まず何の資料が入っているかを把握する。毎回の作業開始時に実行する。

### Step 2: 構成立案
```
notebooklm_draft_outline(notebook_url, document_goal="作りたい資料の目的")
```
NotebookLM に目次案を提案させる。これをベースに構成を決める。

### Step 3: セクション別に情報収集
```
notebooklm_extract_section(notebook_url, topic="調べたいトピック")
```
各章に必要な情報をトピック単位で取得する。全部まとめて取ろうとしない。

### Step 4: 詳細確認
```
notebooklm_research(notebook_url, questions=["具体的な質問1", "質問2", ...])
```
事実確認・数値・定義など、ピンポイントで知りたい情報を複数まとめて取得。

### Step 5: 執筆
収集した情報をもとに資料を作成する。不明点が出たら Step 3/4 に戻る。

## 重要なルール

- **PDFを直接読み込まない**: トークン消費が膨大になるため禁止
- **一度に1セクション分ずつ**: `notebooklm_extract_section` を章ごとに呼ぶ
- **キャッシュ活用**: 同じトピックを繰り返しクエリしない。取得した内容は
  会話内で保持して再利用する
- **notebook_url の省略可**: 明示的な指定がなければデフォルトURLを使う
