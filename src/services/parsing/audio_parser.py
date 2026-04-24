"""
音频解析模块
使用 Whisper 转写听力材料
"""
import asyncio
import hashlib
import json
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from src.core.config import settings
from src.core.exceptions import ParsingError


@dataclass
class TranscriptSegment:
    """转写片段"""
    text: str
    start_time: float  # 秒
    end_time: float
    confidence: float = 1.0


@dataclass
class AudioTranscript:
    """音频转写结果"""
    file_path: str
    content_hash: str
    duration: float  # 秒
    language: str
    segments: List[TranscriptSegment]
    full_text: str


class AudioParser:
    """音频解析器"""

    def __init__(self):
        self.model_name = settings.whisper_model
        self.device = settings.whisper_device
        self._model = None

    def _get_model(self):
        """延迟加载 Whisper 模型"""
        if self._model is None:
            try:
                import whisper
                self._model = whisper.load_model(self.model_name, device=self.device)
            except ImportError:
                raise ParsingError("Whisper 未安装，请运行: pip install openai-whisper")
        return self._model

    def compute_hash(self, file_path: str) -> str:
        """计算文件内容哈希"""
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def get_duration(self, file_path: str) -> float:
        """获取音频时长"""
        try:
            import mutagen
            audio = mutagen.File(file_path)
            if audio:
                return audio.info.length
        except Exception:
            pass

        # 备用方案：使用 ffmpeg
        try:
            import subprocess
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries",
                 "format=duration", "-of", "json", file_path],
                capture_output=True,
                text=True,
            )
            data = json.loads(result.stdout)
            return float(data["format"]["duration"])
        except Exception:
            return 0.0

    async def transcribe(
        self,
        file_path: str,
        language: Optional[str] = None,
    ) -> AudioTranscript:
        """
        转写音频文件

        Args:
            file_path: 音频文件路径
            language: 语言代码（如 "zh", "en"），None 自动检测

        Returns:
            AudioTranscript: 转写结果
        """
        if not Path(file_path).exists():
            raise ParsingError(f"文件不存在: {file_path}")

        try:
            model = self._get_model()
            content_hash = self.compute_hash(file_path)
            duration = self.get_duration(file_path)

            # 转写
            result = model.transcribe(
                file_path,
                language=language,
                verbose=False,
            )

            # 解析片段
            segments = []
            full_text_parts = []

            for seg in result.get("segments", []):
                segment = TranscriptSegment(
                    text=seg["text"].strip(),
                    start_time=seg["start"],
                    end_time=seg["end"],
                    confidence=seg.get("avg_logprob", 0),
                )
                segments.append(segment)
                full_text_parts.append(segment.text)

            return AudioTranscript(
                file_path=file_path,
                content_hash=content_hash,
                duration=duration,
                language=result.get("language", "unknown"),
                segments=segments,
                full_text=" ".join(full_text_parts),
            )

        except Exception as e:
            raise ParsingError(f"音频转写失败: {str(e)}")

    async def transcribe_with_timestamps(
        self,
        file_path: str,
        language: Optional[str] = None,
    ) -> dict:
        """
        转写音频并返回带时间戳的结果

        Returns:
            dict: {
                "text": "完整文本",
                "segments": [
                    {"text": "...", "start": 0.0, "end": 5.0},
                    ...
                ]
            }
        """
        transcript = await self.transcribe(file_path, language)

        return {
            "text": transcript.full_text,
            "segments": [
                {
                    "text": seg.text,
                    "start": seg.start_time,
                    "end": seg.end_time,
                }
                for seg in transcript.segments
            ],
            "language": transcript.language,
            "duration": transcript.duration,
        }

    def to_srt(self, transcript: AudioTranscript) -> str:
        """将转写结果转为 SRT 字幕格式"""
        lines = []
        for i, seg in enumerate(transcript.segments, 1):
            # 时间格式：00:00:00,000
            start = self._format_srt_time(seg.start_time)
            end = self._format_srt_time(seg.end_time)

            lines.append(str(i))
            lines.append(f"{start} --> {end}")
            lines.append(seg.text)
            lines.append("")

        return "\n".join(lines)

    def _format_srt_time(self, seconds: float) -> str:
        """格式化 SRT 时间"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)

        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
