"""
工具函数
"""
import hashlib
import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional


def generate_id(content: str, prefix: str = "doc") -> str:
    """生成唯一 ID"""
    hash_val = hashlib.md5(content.encode()).hexdigest()[:12]
    return f"{prefix}_{hash_val}"


def clean_text(text: str) -> str:
    """清理文本"""
    # 移除多余空白
    text = re.sub(r'\s+', ' ', text)
    # 移除特殊字符
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text)
    return text.strip()


def split_text_by_sentences(
    text: str,
    max_length: int = 512,
    overlap: int = 50,
) -> List[str]:
    """按句子分割文本"""
    # 中文句子结束符
    sentence_endings = re.compile(r'([。！？\n])')

    # 分割句子
    parts = sentence_endings.split(text)
    sentences = []
    for i in range(0, len(parts) - 1, 2):
        if i + 1 < len(parts):
            sentences.append(parts[i] + parts[i + 1])
        else:
            sentences.append(parts[i])

    # 合并为块
    chunks = []
    current_chunk = ""
    current_length = 0

    for sentence in sentences:
        sentence_len = len(sentence)

        if current_length + sentence_len > max_length and current_chunk:
            chunks.append(current_chunk.strip())
            # 保留重叠部分
            overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
            current_chunk = overlap_text + sentence
            current_length = len(current_chunk)
        else:
            current_chunk += sentence
            current_length += sentence_len

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


def extract_json_from_text(text: str) -> Optional[Dict[str, Any]]:
    """从文本中提取 JSON"""
    json_match = re.search(r'\{[\s\S]*\}', text)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            return None
    return None


def format_datetime(dt: datetime, fmt: str = "default") -> str:
    """格式化日期时间"""
    formats = {
        "default": "%Y-%m-%d %H:%M:%S",
        "date": "%Y-%m-%d",
        "time": "%H:%M:%S",
        "chinese": "%Y年%m月%d日 %H:%M",
    }

    return dt.strftime(formats.get(fmt, formats["default"]))


def calculate_sm2_interval(
    quality: int,
    previous_interval: int,
    previous_ef: float,
) -> tuple:
    """
    SM-2 算法计算复习间隔

    Args:
        quality: 回忆质量 (0-5)
        previous_interval: 上次间隔
        previous_ef: 上次难度因子

    Returns:
        tuple: (新间隔, 新难度因子)
    """
    # 质量低于3表示需要重新学习
    if quality < 3:
        return 1, previous_ef

    # 计算新难度因子
    new_ef = previous_ef + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    new_ef = max(1.3, new_ef)

    # 计算新间隔
    if previous_interval == 0:
        new_interval = 1
    elif previous_interval == 1:
        new_interval = 6
    else:
        new_interval = int(previous_interval * new_ef)

    return new_interval, new_ef


def normalize_score(score: float, min_val: float = 0, max_val: float = 1) -> float:
    """归一化分数"""
    if max_val == min_val:
        return 0.5
    return (score - min_val) / (max_val - min_val)


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """合并多个字典"""
    result = {}
    for d in dicts:
        result.update(d)
    return result


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """截断文本"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def is_chinese(text: str) -> bool:
    """判断是否为中文"""
    chinese_pattern = re.compile(r'[\u4e00-\u9fff]')
    return bool(chinese_pattern.search(text))


def detect_language(text: str) -> str:
    """检测语言"""
    # 简单的语言检测
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    english_chars = len(re.findall(r'[a-zA-Z]', text))

    if chinese_chars > english_chars:
        return "zh"
    elif english_chars > 0:
        return "en"
    else:
        return "unknown"


def extract_keywords(text: str, top_n: int = 5) -> List[str]:
    """提取关键词（简单实现）"""
    # 移除停用词
    stopwords = {"的", "是", "在", "了", "和", "与", "或", "等", "这", "那", "有", "为"}

    # 分词（简单按空格和标点分割）
    words = re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z]+', text.lower())

    # 过滤并统计
    word_freq = {}
    for word in words:
        if word not in stopwords and len(word) > 1:
            word_freq[word] = word_freq.get(word, 0) + 1

    # 排序返回
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    return [w[0] for w in sorted_words[:top_n]]


def build_citation(
    source: str,
    page: Optional[int] = None,
    section: Optional[str] = None,
) -> str:
    """构建引用文本"""
    parts = [source]

    if section:
        parts.append(section)

    if page:
        parts.append(f"第{page}页")

    return " - ".join(parts)
