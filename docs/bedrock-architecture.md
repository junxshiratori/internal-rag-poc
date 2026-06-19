# AWS Bedrock版 構成案

## 位置づけ

このドキュメントは、ローカルで実装した社内資料RAG検索PoCを、AWS Bedrock構成へ拡張する場合の設計メモである。

現時点でAWS上に構築したものではない。
実装済みなのは、Python / FastAPI / Chroma / local embedding / Dify連携によるローカルRAG APIである。

AWS版は、案件面談で「クラウド構成にする場合はどう設計するか」を説明するための構成案として整理する。

## ローカル版で実装済みの範囲

- PDF / Markdown / CSVの読み込み
- Document形式への統一
- チャンク分割
- local embeddingによるベクトル化
- Chromaへの保存
- 類似チャンク検索
- 根拠付き回答生成
- FastAPI /ask エンドポイント
- Dify HTTP Requestノードからの呼び出し

## AWS版の想定構成

Dify / Web / curl
  ↓ HTTPS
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

## 各サービスの役割

| AWSサービス | 役割 |
|---|---|
| Amazon S3 | PDF / Markdown / CSVなどの社内資料を保存する |
| Knowledge Bases for Amazon Bedrock | S3上の資料を取り込み、検索・RAG回答生成を行う |
| Amazon Bedrock | Claude / TitanなどのFoundation Modelを利用する |
| AWS Lambda | /ask 相当のAPI処理を実装する |
| Amazon API Gateway | Difyや外部クライアントからHTTPSで呼び出す入口 |
| Amazon CloudWatch | Lambda/API Gatewayのログ、エラー、実行時間を確認する |
| AWS IAM | LambdaやKnowledge Baseが必要なAWSリソースへアクセスする権限管理 |
| AWS Secrets Manager | Dify連携用APIキーや外部SaaSトークンを管理する場合に利用する |

## ローカル版との対応関係

| ローカルPoC | AWS Bedrock版 |
|---|---|
| data/raw/ | S3 bucket |
| loaders.py | S3 Data Source / Knowledge Base ingestion |
| chunker.py | Knowledge Baseのチャンク設定 |
| local embedding | Bedrock側のEmbeddingモデル |
| Chroma | Knowledge BaseのVector Store |
| chain.py | RetrieveAndGenerate |
| FastAPI /ask | API Gateway + Lambda |
| .env | Lambda環境変数 / Secrets Manager |
| Dify HTTP Request | API Gateway endpoint呼び出し |

## APIイメージ

Request:

{
  "question": "交通費の精算期限はいつですか？"
}

Response:

{
  "question": "交通費の精算期限はいつですか？",
  "answer": "交通費は月末締めで翌月5営業日以内に申請してください。",
  "sources": [
    {
      "file_name": "sample_faq.csv",
      "location": "s3://example-bucket/docs/sample_faq.csv",
      "score": 0.83
    }
  ],
  "provider": "aws_bedrock",
  "needs_human_review": false
}

## 最小構築ステップ案

AWS契約後に構築する場合は、以下の順で進める。

1. S3 bucketを作成する
2. サンプル資料をS3へアップロードする
3. Bedrockで利用モデルのアクセスを有効化する
4. Knowledge Baseを作成する
5. S3 data sourceをKnowledge Baseに接続する
6. Data sourceを同期する
7. Bedrock Console上で検索・回答を確認する
8. LambdaからKnowledge Baseを呼び出す
9. API GatewayでLambdaをHTTPS公開する
10. Dify HTTP RequestノードからAPI Gateway endpointを呼び出す

## セキュリティ注意点

- API Gatewayを外部公開する場合は認証を付ける
- /reindex 相当の管理操作は外部公開しない
- IAMは最小権限にする
- S3 bucketは公開しない
- CloudWatch Logsに個人情報や機密情報を出しすぎない
- Dify連携用の共有キーを使う場合はSecrets Managerで管理する

## 面談での説明文

ローカル版では、Python / FastAPI / Chroma / local embedding を使って、社内資料RAG検索APIを実装しました。
PDF、Markdown、CSVを読み込み、チャンク分割、ベクトル化、類似検索、根拠付き回答生成、DifyからのHTTP Request呼び出しまで確認しています。

AWS版については、S3に資料を配置し、Knowledge Bases for Amazon BedrockでRAG部分をマネージド化し、Lambda / API Gateway経由でDifyから呼び出す構成案を整理しています。
現時点ではAWS上での実装ではなく、クラウド展開時の設計案です。
