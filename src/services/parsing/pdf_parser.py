"""
PDF 解析模块
使用 PyMuPDF 提取文本，PaddleOCR 处理扫描件
"""
import asyncio
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

from src.core.config import settings
from src.core.exceptions import ParsingError


@dataclass
class ParsedChunk:
    """解析后的文本块"""
    content: str
    page_number: int
    char_start: int
    char_end: int
    is_table: bool = False
    table_markdown: Optional[str] = None
    is_formula: bool = False
    formula_latex: Optional[str] = None


@dataclass
class ParsedDocument:
    """解析后的文档"""
    file_path: str
    content_hash: str
    total_pages: int
    chunks: List[ParsedChunk]
    metadata: dict


class PDFParser:
    """PDF 解析器"""

    def __init__(self):
        self.chunk_size = settings.chunk_size
        self.chunk_overlap = settings.chunk_overlap
        self._fitz = None  # PyMuPDF
        self._ocr = None  # PaddleOCR

    def _get_fitz(self):
        """延迟加载 PyMuPDF"""
        if self._fitz is None:
            try:
                import fitz
                self._fitz = fitz
            except ImportError:
                raise ParsingError("PyMuPDF 未安装，请运行: pip install pymupdf")
        return self._fitz

    def _get_ocr(self):
        """延迟加载 PaddleOCR"""
        if self._ocr is None:
            try:
                from paddleocr import PaddleOCR
                self._ocr = PaddleOCR(
                    use_angle_cls=True,
                    lang="ch",
                    show_log=False,
                )
            except ImportError:
                raise ParsingError("PaddleOCR 未安装，请运行: pip install paddleocr")
        return self._ocr

    def compute_hash(self, file_path: str) -> str:
        """计算文件内容哈希"""
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def extract_text_from_page(self, page) -> Tuple[str, bool]:
        """
        从页面提取文本
        返回: (文本内容, 是否需要OCR)
        """
        fitz = self._get_fitz()
        text = page.get_text()

        # 如果文本太少，可能是扫描件，需要 OCR
        if len(text.strip()) < 50:
            return text, True

        return text, False

    def ocr_page(self, page) -> str:
        """对页面进行 OCR"""
        fitz = self._get_fitz()

        try:
            ocr = self._get_ocr()
        except ParsingError:
            # PaddleOCR 未安装，跳过 OCR，返回空文本
            return ""

        try:
            # 将页面转为图片
            mat = fitz.Matrix(2.0, 2.0)  # 放大提高 OCR 精度
            pix = page.get_pixmap(matrix=mat)

            # 转为 numpy 数组
            import numpy as np
            img_data = pix.tobytes("png")
            import io
            from PIL import Image
            img = Image.open(io.BytesIO(img_data))
            img_array = np.array(img)

            # OCR 识别
            result = ocr.ocr(img_array, cls=True)

            # 拼接文本
            text_lines = []
            if result and result[0]:
                for line in result[0]:
                    if line and len(line) >= 2:
                        text_lines.append(line[1][0])

            return "\n".join(text_lines)
        except Exception as e:
            # OCR 失败时返回空文本
            print(f"OCR failed: {e}")
            return ""

    def split_into_chunks(
        self,
        text: str,
        page_number: int,
        start_offset: int = 0,
    ) -> List[ParsedChunk]:
        """将文本分割成块"""
        if not text.strip():
            return []

        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = min(start + self.chunk_size, text_len)

            # 尝试在句子边界分割
            if end < text_len:
                # 向后查找句子结束符
                for i in range(end, min(end + 100, text_len)):
                    if text[i] in "。！？.!?\n":
                        end = i + 1
                        break

            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(ParsedChunk(
                    content=chunk_text,
                    page_number=page_number,
                    char_start=start_offset + start,
                    char_end=start_offset + end,
                ))

            start = end - self.chunk_overlap
            if start < 0:
                start = 0
            if start >= text_len:
                break

        return chunks

    def parse_sync(self, file_path: str) -> ParsedDocument:
        """同步解析 PDF 文件（用于线程池）"""
        return asyncio.run(self.parse(file_path))

    async def parse(self, file_path: str) -> ParsedDocument:
        """解析 PDF 文件"""
        fitz = self._get_fitz()

        if not Path(file_path).exists():
            raise ParsingError(f"文件不存在: {file_path}")

        try:
            # 计算哈希
            content_hash = self.compute_hash(file_path)

            # 打开文档
            doc = fitz.open(file_path)
            total_pages = len(doc)

            all_chunks = []
            char_offset = 0

            for page_num in range(total_pages):
                try:
                    page = doc[page_num]
                    text, need_ocr = self.extract_text_from_page(page)

                    if need_ocr:
                        # 尝试 OCR，如果失败则使用原始文本
                        ocr_text = self.ocr_page(page)
                        if ocr_text.strip():
                            text = ocr_text

                    # 分块
                    if text.strip():
                        chunks = self.split_into_chunks(text, page_num + 1, char_offset)
                        all_chunks.extend(chunks)
                        char_offset += len(text)
                except Exception as e:
                    # 单页解析失败，跳过该页
                    print(f"Page {page_num + 1} parsing failed: {e}")
                    continue

            doc.close()

            return ParsedDocument(
                file_path=file_path,
                content_hash=content_hash,
                total_pages=total_pages,
                chunks=all_chunks,
                metadata={
                    "file_type": "pdf",
                    "total_pages": total_pages,
                },
            )

        except Exception as e:
            raise ParsingError(f"PDF 解析失败: {str(e)}")

    async def parse_with_tables(
        self,
        file_path: str,
    ) -> ParsedDocument:
        """解析 PDF 文件（包含表格提取）"""
        # 基础解析
        doc = await self.parse(file_path)

        # 额外提取表格
        try:
            import pdfplumber

            tables = []
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = page.extract_tables()
                    for table in page_tables:
                        if table:
                            # 转为 Markdown
                            md = self._table_to_markdown(table)
                            tables.append({
                                "page": page_num + 1,
                                "markdown": md,
                            })

            # 更新元数据
            doc.metadata["tables"] = tables

        except ImportError:
            pass  # pdfplumber 未安装，跳过表格提取

        return doc

    def _table_to_markdown(self, table: List[List[str]]) -> str:
        """将表格转为 Markdown"""
        if not table:
            return ""

        lines = []
        for i, row in enumerate(table):
            # 清理单元格
            cells = [str(cell).replace("\n", " ") if cell else "" for cell in row]
            lines.append("| " + " | ".join(cells) + " |")

            # 添加表头分隔符
            if i == 0:
                lines.append("| " + " | ".join(["---"] * len(row)) + " |")

        return "\n".join(lines)
