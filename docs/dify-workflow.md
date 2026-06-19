# Dify連携手順

## 目的

FastAPIで実装した社内資料RAG検索API `/ask` を、Dify WorkflowのHTTP Requestノードから呼び出す。

RAG本体はPython / FastAPI側で管理し、Difyは以下を担当する。

- 質問入力
- HTTP RequestによるRAG API呼び出し
- レスポンス整形
- 回答表示

## 全体構成

Dify Workflow:

Start
↓
HTTP Request
↓
Code
↓
Output

FastAPI:

POST /ask

## FastAPI側のAPI

### Endpoint

POST /ask

ローカル:

http://127.0.0.1:8000/ask

ngrok利用時:

https://your-public-rag-api.example.com/ask

## Request JSON

{
  "question": "交通費の精算期限はいつですか？",
  "top_k": 5
}

## Response JSON

{
  "question": "交通費の精算期限はいつですか？",
  "answer": "交通費は月末締めで翌月5営業日以内に申請してください。",
  "sources": [
    {
      "file_name": "sample_faq.csv",
      "file_type": "csv",
      "page_number": "",
      "line_start": 4,
      "line_end": 4,
      "row_number": 3,
      "similarity": 0.8358,
      "distance": 0.1642,
      "text": "category: 経費\nquestion: 交通費の精算期限はいつですか？\nanswer: 交通費は月末締めで翌月5営業日以内に申請してください。"
    }
  ],
  "confidence": 0.8357887864112854,
  "needs_human_review": false,
  "provider": "local_extractive"
}

## Dify Workflow設定

### 1. Startノード

入力フィールドを追加する。

- 変数名: question
- 表示名: 質問
- 型: Text
- 必須: ON

### 2. HTTP Requestノード

Method:

POST

URL:

https://your-public-rag-api.example.com/ask

Headers:

Content-Type: application/json

Body:

{
  "question": "{{question}}",
  "top_k": 5
}

Dify画面上では、変数ピッカーから Startノードの `question` を選択して設定する。

### 3. Codeノード

HTTP Requestノードの `body` は文字列として返るため、CodeノードでJSONとしてパースし、表示用テキストに整形する。

入力変数:

- body = HTTP Request.body

Pythonコード:

import json


def main(body: str) -> dict:
    data = json.loads(body)

    answer = data.get("answer", "")
    confidence = data.get("confidence", "")
    needs_human_review = data.get("needs_human_review", "")
    sources = data.get("sources", [])

    source_lines = []

    for source in sources:
        file_name = source.get("file_name", "")
        line_start = source.get("line_start", "")
        line_end = source.get("line_end", "")
        page_number = source.get("page_number", "")
        similarity = source.get("similarity", "")

        if page_number:
            location = f"p.{page_number}"
        elif line_start and line_end and line_start != line_end:
            location = f"lines {line_start}-{line_end}"
        elif line_start:
            location = f"line {line_start}"
        else:
            location = ""

        source_lines.append(
            f"- {file_name} {location} / similarity: {similarity}"
        )

    sources_text = "\n".join(source_lines) if source_lines else "- 根拠資料なし"

    final_answer = f"""{answer}

---

根拠:
{sources_text}

confidence: {confidence}
needs_human_review: {needs_human_review}
"""

    return {
        "answer": answer,
        "sources_text": sources_text,
        "confidence": str(confidence),
        "needs_human_review": str(needs_human_review),
        "final_answer": final_answer,
    }

### 4. Outputノード

出力変数:

- answer = Code.final_answer

## Difyでの表示例

交通費は月末締めで翌月5営業日以内に申請してください。

---

根拠:
- sample_faq.csv line 4 / similarity: 0.8358

confidence: 0.8357887864112854
needs_human_review: False

## Difyを使う意味

- RAG APIを業務ワークフローに組み込める
- Dify側で質問入力や回答表示をノーコード寄りに作れる
- RAG本体の検索、Embedding、Chroma、回答生成ロジックはFastAPI側に分離できる
- 将来的に有人確認、Slack通知、Google Sheets記録などを追加しやすい
- APIキーや検索ロジックをDify側に直接持たせない設計にできる

## 注意点

- Dify Cloudから `127.0.0.1:8000` は呼べない
- ローカル検証ではngrokなどでFastAPIを一時公開する
- ngrok URLは一時的な検証用に留める
- `/reindex` はDifyから呼ばない
- 外部公開する場合は認証、rate limit、ログ、入力制限を追加する
