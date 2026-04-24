"""
表格提取模块
使用 pdfplumber 提取表格并转为 Markdown
"""
import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from src.core.exceptions import ParsingError


@dataclass
class ExtractedTable:
    """提取的表格"""
    page_number: int
    rows: List[List[str]]
    markdown: str
    bbox: Optional[tuple] = None  # (x0, y0, x1, y1)


class TableExtractor:
    """表格提取器"""

    def __init__(self):
        self._pdfplumber = None

    def _get_pdfplumber(self):
        """延迟加载 pdfplumber"""
        if self._pdfplumber is None:
            try:
                import pdfplumber
                self._pdfplumber = pdfplumber
            except ImportError:
                raise ParsingError("pdfplumber 未安装，请运行: pip install pdfplumber")
        return self._pdfplumber

    def extract_tables_from_page(self, page) -> List[ExtractedTable]:
        """从页面提取表格"""
        tables = []
        raw_tables = page.extract_tables()

        for table in raw_tables:
            if not table or not any(table):
                continue

            markdown = self.to_markdown(table)
            tables.append(ExtractedTable(
                page_number=page.page_number + 1,
                rows=table,
                markdown=markdown,
            ))

        return tables

    def extract_tables(self, file_path: str) -> List[ExtractedTable]:
        """
        从 PDF 提取所有表格

        Args:
            file_path: PDF 文件路径

        Returns:
            List[ExtractedTable]: 提取的表格列表
        """
        pdfplumber = self._get_pdfplumber()

        if not Path(file_path).exists():
            raise ParsingError(f"文件不存在: {file_path}")

        all_tables = []

        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    tables = self.extract_tables_from_page(page)
                    all_tables.extend(tables)

            return all_tables

        except Exception as e:
            raise ParsingError(f"表格提取失败: {str(e)}")

    def to_markdown(self, table: List[List[str]]) -> str:
        """
        将表格转为 Markdown 格式

        Args:
            table: 二维列表，每行是一个列表

        Returns:
            str: Markdown 格式的表格
        """
        if not table:
            return ""

        lines = []
        col_count = max(len(row) for row in table) if table else 0

        for i, row in enumerate(table):
            # 补齐列数
            cells = list(row) + [""] * (col_count - len(row))
            # 清理单元格内容
            cells = [
                str(cell).replace("\n", " ").replace("|", "\\|") if cell else ""
                for cell in cells
            ]
            lines.append("| " + " | ".join(cells) + " |")

            # 添加表头分隔符
            if i == 0:
                lines.append("| " + " | ".join(["---"] * col_count) + " |")

        return "\n".join(lines)

    def to_html(self, table: List[List[str]]) -> str:
        """将表格转为 HTML 格式"""
        if not table:
            return ""

        lines = ["<table>"]

        for i, row in enumerate(table):
            tag = "th" if i == 0 else "td"
            cells = "".join(
                f"<{tag}>{cell if cell else ''}</{tag}>"
                for cell in row
            )
            lines.append(f"<tr>{cells}</tr>")

        lines.append("</table>")
        return "\n".join(lines)

    def extract_and_format(
        self,
        file_path: str,
        format: str = "markdown",
    ) -> List[dict]:
        """
        提取表格并格式化

        Args:
            file_path: PDF 文件路径
            format: 输出格式 ("markdown" 或 "html")

        Returns:
            List[dict]: [{"page": 1, "content": "...", "rows": 5, "cols": 3}, ...]
        """
        tables = self.extract_tables(file_path)
        results = []

        for table in tables:
            content = table.markdown if format == "markdown" else self.to_html(table.rows)
            results.append({
                "page": table.page_number,
                "content": content,
                "rows": len(table.rows),
                "cols": max(len(row) for row in table.rows) if table.rows else 0,
            })

        return results


async def extract_tables_async(file_path: str) -> List[ExtractedTable]:
    """异步提取表格"""
    extractor = TableExtractor()
    return await asyncio.to_thread(extractor.extract_tables, file_path)
