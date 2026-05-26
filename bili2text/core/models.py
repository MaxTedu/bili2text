from pathlib import Path
from typing import List
from pydantic import BaseModel


class VideoInfo(BaseModel):
    bvid: str
    title: str
    page: int = 1


class Segment(BaseModel):
    start: float
    end: float
    text: str


class TranscriptResult(BaseModel):
    video_info: VideoInfo
    segments: List[Segment]

    def to_markdown(self, include_timestamp: bool = True) -> str:
        lines = [f"# {self.video_info.title}"]
        if self.video_info.page > 1:
            lines.append(f"**分P: {self.video_info.page}**\n")
        
        for seg in self.segments:
            if include_timestamp:
                from .utils import format_timestamp
                ts = format_timestamp(seg.start)
                lines.append(f"[{ts}] {seg.text}")
            else:
                lines.append(seg.text)
        
        return "\n".join(lines)

    def save(self, filepath: Path, include_timestamp: bool = True) -> None:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        filepath.write_text(self.to_markdown(include_timestamp), encoding="utf-8")