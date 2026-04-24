"""
Vocab Agent
单词查询、例句生成、记忆曲线提醒
"""
import asyncio
from dataclasses import dataclass
from typing import List, Optional, Dict, Any

from openai import AsyncOpenAI

from src.core.config import settings


@dataclass
class VocabEntry:
    """词汇条目"""
    word: str
    phonetic: Optional[str] = None
    meaning: str = ""
    examples: List[str] = None
    synonyms: List[str] = None
    antonyms: List[str] = None
    etymology: Optional[str] = None
    memory_tips: List[str] = None

    def __post_init__(self):
        if self.examples is None:
            self.examples = []
        if self.synonyms is None:
            self.synonyms = []
        if self.antonyms is None:
            self.antonyms = []
        if self.memory_tips is None:
            self.memory_tips = []


class VocabAgent:
    """Vocab Agent - 词汇辅导"""

    def __init__(self):
        self.llm = AsyncOpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
            timeout=30.0,
            max_retries=2,
        )
        self.model = settings.model_name

    async def _call_llm_with_retry(self, messages: List[Dict[str, str]], max_tokens: int = 500, temperature: float = 0.3):
        """带重试的 LLM 调用"""
        last_error = None
        for attempt in range(3):
            try:
                return await self.llm.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
            except Exception as e:
                last_error = e
                error_msg = str(e)
                if "502" in error_msg or "server_error" in error_msg:
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise
        raise last_error

    async def lookup(self, word: str, context: str = None) -> VocabEntry:
        """
        查询单词

        Args:
            word: 单词
            context: 上下文（用于确定词义）

        Returns:
            VocabEntry: 词汇信息
        """
        prompt = self._build_lookup_prompt(word, context)

        response = await self._call_llm_with_retry(
            messages=[{"role": "user", "content": prompt}]
        )

        return self._parse_vocab_response(word, response.choices[0].message.content)

    def _build_lookup_prompt(self, word: str, context: str = None) -> str:
        """构建查词提示"""
        context_part = f"\n上下文: {context}" if context else ""

        return f"""请提供单词 "{word}" 的详细信息，以 JSON 格式返回。{context_part}

返回格式:
{{
    "word": "单词",
    "phonetic": "音标",
    "meaning": "中文释义（多个词性用换行分隔）",
    "examples": ["例句1", "例句2", "例句3"],
    "synonyms": ["同义词1", "同义词2"],
    "antonyms": ["反义词1", "反义词2"],
    "etymology": "词源说明",
    "memory_tips": ["记忆技巧1", "记忆技巧2"]
}}

只返回 JSON，不要解释。"""

    def _parse_vocab_response(self, word: str, response: str) -> VocabEntry:
        """解析词汇响应"""
        import json
        import re

        # 提取 JSON
        json_match = re.search(r'\{[\s\S]*\}', response)
        if not json_match:
            return VocabEntry(word=word, meaning="无法获取释义")

        try:
            data = json.loads(json_match.group())
            return VocabEntry(
                word=data.get("word", word),
                phonetic=data.get("phonetic"),
                meaning=data.get("meaning", ""),
                examples=data.get("examples", []),
                synonyms=data.get("synonyms", []),
                antonyms=data.get("antonyms", []),
                etymology=data.get("etymology"),
                memory_tips=data.get("memory_tips", []),
            )
        except Exception:
            return VocabEntry(word=word, meaning="解析失败")

    async def generate_examples(
        self,
        word: str,
        count: int = 3,
        context: str = None,
    ) -> List[str]:
        """
        生成例句

        Args:
            word: 单词
            count: 例句数量
            context: 上下文主题

        Returns:
            List[str]: 例句列表
        """
        context_part = f"，主题为{context}" if context else ""

        prompt = f"""请为单词 "{word}" 生成 {count} 个例句{context_part}。

要求:
1. 例句难度适中，适合考研/托福/雅思备考
2. 每个例句后附带中文翻译
3. 例句应展示单词的不同用法

格式:
1. English sentence. (中文翻译)
2. ...
"""

        response = await self.llm.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.7,
        )

        # 解析例句
        text = response.choices[0].message.content
        examples = []
        for line in text.split("\n"):
            line = line.strip()
            if line and line[0].isdigit():
                # 移除序号
                example = line.split(".", 1)[-1].strip()
                if example:
                    examples.append(example)

        return examples[:count]

    async def get_memory_tips(self, word: str) -> List[str]:
        """获取记忆技巧"""
        prompt = f"""请为单词 "{word}" 提供 3-5 个记忆技巧。

包括:
1. 词根词缀分析
2. 联想记忆
3. 谐音记忆（如果适用）
4. 场景记忆

请直接列出技巧，每行一个。"""

        response = await self.llm.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.7,
        )

        tips = []
        for line in response.choices[0].message.content.split("\n"):
            line = line.strip()
            if line:
                # 移除序号
                if line[0].isdigit() and "." in line:
                    line = line.split(".", 1)[-1].strip()
                tips.append(line)

        return tips[:5]

    async def quiz(self, word: str, quiz_type: str = "meaning") -> dict:
        """
        生成词汇测验

        Args:
            word: 单词
            quiz_type: 测验类型 (meaning/spelling/usage)

        Returns:
            dict: 测验题目
        """
        if quiz_type == "meaning":
            return await self._meaning_quiz(word)
        elif quiz_type == "spelling":
            return await self._spelling_quiz(word)
        else:
            return await self._usage_quiz(word)

    async def _meaning_quiz(self, word: str) -> dict:
        """词义测验"""
        prompt = f"""请为单词 "{word}" 生成一道选择题测验。

返回 JSON 格式:
{{
    "question": "题目",
    "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
    "answer": "正确答案字母",
    "explanation": "答案解析"
}}"""

        response = await self.llm.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.5,
        )

        import json
        import re
        json_match = re.search(r'\{[\s\S]*\}', response.choices[0].message.content)
        if json_match:
            return json.loads(json_match.group())
        return {}

    async def _spelling_quiz(self, word: str) -> dict:
        """拼写测验"""
        return {
            "question": f"请拼写以下释义对应的单词",
            "hint": f"提示: {word[:2]}...",
            "answer": word,
        }

    async def _usage_quiz(self, word: str) -> dict:
        """用法测验"""
        prompt = f"""请为单词 "{word}" 生成一道填空题测验。

返回 JSON 格式:
{{
    "sentence": "包含空格的句子，用 ___ 表示空格",
    "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
    "answer": "正确答案字母",
    "explanation": "答案解析"
}}"""

        response = await self.llm.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.5,
        )

        import json
        import re
        json_match = re.search(r'\{[\s\S]*\}', response.choices[0].message.content)
        if json_match:
            return json.loads(json_match.group())
        return {}
