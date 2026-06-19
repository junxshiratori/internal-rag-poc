# 社内資料RAG検索 PoC

Python / FastAPI / Chroma / Dify を使った、社内資料向けRAG検索APIのPoCです。

PDF、Markdown、CSV形式の資料を読み込み、チャンク分割、Embedding、ベクトルDB保存、類似検索、根拠付き回答生成までを実装しています。

Dify WorkflowからFastAPIの /ask エンドポイントをHTTP Requestで呼び出し、回答・根拠・confidenceを表示する構成まで確認しています。

## 主な機能

- PDF / Markdown / CSVの読み込み
- Document形式への正規化
- チャンク分割
- local embeddingによるベクトル化
- Chromaへの保存
- 類似チャンク検索
- 根拠付き回答生成
- 資料内に根拠がない場合の回答制御
- FastAPIによるAPI化
- Dify WorkflowからのHTTP Request連携
- AWS Bedrock版の構成案整理

## 使用技術

- Python
- FastAPI
- Chroma
- sentence-transformers
- pandas
- pypdf
- Dify Workflow
- ngrok
- Git

## ディレクトリ構成

- app/
  - FastAPI本体、RAG処理
- app/rag/
  - loader、chunker、embedding、vectorstore、chain
- scripts/
  - reindex、search、ask用CLI
- data/raw/
  - サンプル資料
- docs/
  - Dify連携手順、AWS Bedrock構成案、ポートフォリオ文面

## セットアップ

Python 3.12を使用します。

1. 仮想環境を作成

uv venv --python 3.12 .venv

2. 仮想環境を有効化

source .venv/bin/activate

3. 依存パッケージをインストール

uv pip install -r requirements.txt

4. 環境変数ファイルを作成

cp .env.example .env

## インデックス作成

python scripts/reindex.py

## CLIで質問する

python scripts/ask.py "交通費の精算期限はいつですか？"

出力例:

Answer:
交通費は月末締めで翌月5営業日以内に申請してください。

Sources:
[1] sample_faq.csv line 4
similarity: 0.8358

## FastAPI起動

uvicorn app.main:app --reload

ヘルスチェック:

curl http://127.0.0.1:8000/health

質問API:

curl -s -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"交通費の精算期限はいつですか？","top_k":5}'

## Dify連携

Dify Workflowでは以下の構成で連携しています。

Start
↓
HTTP Request
↓
Code
↓
Output

Dify側では質問入力、HTTP Request、レスポンス整形、回答表示を担当し、RAG本体の検索・Embedding・回答生成ロジックはFastAPI側に分離しています。

詳細は docs/dify-workflow.md を参照してください。

## AWS Bedrock構成案

AWS上で展開する場合は、以下の構成を想定しています。

Dify / Web / curl
↓
API Gateway
↓
Lambda
↓
Amazon Bedrock Knowledge Bases
↓
S3 Data Source
↓
Vector Store
↓
Foundation Model

現時点ではAWS上に実装したものではなく、クラウド展開時の設計案として整理しています。

詳細は docs/bedrock-architecture.md を参照してください。

## 注意事項

- .env はGit管理対象外です
- data/chroma/ はGit管理対象外です
- OpenAI APIキーなどの秘密情報は含めていません
- AWS Bedrock版は構成案であり、実AWS環境へのデプロイは未実施です

## ポートフォリオ説明

社内資料RAG検索PoCとして、Python / FastAPI / Chroma / local embedding を用いたRAG APIを実装しました。PDF、Markdown、CSV形式の資料を読み込み、チャンク分割、ベクトル化、類似検索、根拠付き回答生成までを構築しています。

FastAPIで /ask エンドポイントを作成し、Dify WorkflowのHTTP Requestノードから呼び出す構成も実装しました。Dify側では質問入力、API呼び出し、レスポンス整形、回答表示を担当し、RAG本体の検索・Embedding・回答生成ロジックはPython側に分離しています。
