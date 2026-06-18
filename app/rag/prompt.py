from app.rag.document import SearchResult


RAG_SYSTEM_RULES = """
あなたは社内資料検索アシスタントです。

ルール:
- 与えられた資料の内容だけを根拠に回答してください。
- 資料に根拠がない場合は「資料内では確認できません」と答えてください。
- 推測で断定しないでください。
- 事実と推測を混ぜないでください。
- 回答には根拠資料を必ず紐づけてください。
""".strip()


def build_context(results: list[SearchResult]) -> str:
    """
    LLMへ渡すためのコンテキスト文字列を作成する。
    今後OpenAI / Bedrockへ切り替える場合に利用する。
    """

    blocks: list[str] = []

    for index, result in enumerate(results, start=1):
        metadata = result.metadata

        location_parts: list[str] = []

        if metadata.get("page_number"):
            location_parts.append(f"page={metadata.get('page_number')}")

        if metadata.get("line_start"):
            line_start = metadata.get("line_start")
            line_end = metadata.get("line_end")

            if line_end and line_end != line_start:
                location_parts.append(f"lines={line_start}-{line_end}")
            else:
                location_parts.append(f"line={line_start}")

        if metadata.get("row_number"):
            location_parts.append(f"row={metadata.get('row_number')}")

        location = ", ".join(location_parts) if location_parts else "location=unknown"

        blocks.append(
            "\n".join(
                [
                    f"[Source {index}]",
                    f"file_name: {metadata.get('file_name', '')}",
                    f"file_type: {metadata.get('file_type', '')}",
                    f"similarity: {result.similarity:.4f}",
                    f"location: {location}",
                    "text:",
                    result.text,
                ]
            )
        )

    return "\n\n---\n\n".join(blocks)


def build_rag_prompt(question: str, results: list[SearchResult]) -> str:
    """
    RAG回答生成用プロンプトを作成する。
    """

    context = build_context(results)

    return f"""
{RAG_SYSTEM_RULES}

# 質問
{question}

# 参照資料
{context}

# 回答形式
回答:
根拠:
- file_name / page または line
""".strip()
