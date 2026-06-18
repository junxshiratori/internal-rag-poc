from dataclasses import dataclass, field
from typing import Any


@dataclass
class Document:
    """
    RAGで扱う共通Document形式。

    PDF / Markdown / CSV など、元ファイルの形式に関係なく、
    後続処理ではこの形式に統一して扱う。
    """

    text: str
    source: str
    file_name: str
    file_type: str
    page_number: int | None = None
    line_start: int | None = None
    line_end: int | None = None
    row_number: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_metadata(self) -> dict[str, Any]:
        """
        ChromaなどのベクトルDBへ保存するためのメタデータを返す。
        Noneは保存時に扱いづらいため、空文字に寄せる。
        """
        base_metadata = {
            "source": self.source,
            "file_name": self.file_name,
            "file_type": self.file_type,
            "page_number": self.page_number if self.page_number is not None else "",
            "line_start": self.line_start if self.line_start is not None else "",
            "line_end": self.line_end if self.line_end is not None else "",
            "row_number": self.row_number if self.row_number is not None else "",
        }

        return {**base_metadata, **self.metadata}
