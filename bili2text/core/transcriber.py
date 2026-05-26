from pathlib import Path
from typing import List, Optional
import faster_whisper
from loguru import logger
from ..config import MODEL_DIR, MODEL_SIZE, DEVICE, COMPUTE_TYPE
from .models import VideoInfo, Segment, TranscriptResult


class TranscriptionError(Exception):
    pass


_model_cache: Optional[faster_whisper.WhisperModel] = None


def _get_model() -> faster_whisper.WhisperModel:
    global _model_cache
    if _model_cache is None:
        import os
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        
        model_bin = MODEL_DIR / "model.bin"
        
        if model_bin.exists():
            logger.info(f"加载本地模型: {model_bin}")
            _model_cache = faster_whisper.WhisperModel(
                str(MODEL_DIR),
                device=DEVICE,
                compute_type=COMPUTE_TYPE,
            )
        else:
            logger.info(f"下载 faster-whisper 模型: {MODEL_SIZE} (来源: ModelScope)")
            os.environ["MODELSCOPE_CACHE"] = str(MODEL_DIR)
            _model_cache = faster_whisper.WhisperModel(
                MODEL_SIZE,
                device=DEVICE,
                compute_type=COMPUTE_TYPE,
                download_root=str(MODEL_DIR),
            )
    return _model_cache


def transcribe(audio_path: Path, video_info: VideoInfo) -> TranscriptResult:
    if not audio_path.exists():
        raise TranscriptionError(f"音频文件不存在: {audio_path}")
    
    try:
        model = _get_model()
        logger.info(f"开始语音识别: {audio_path}")
        
        segments, info = model.transcribe(
            str(audio_path),
            language="zh",
            vad_filter=True,
        )
        
        result_segments: List[Segment] = []
        for seg in segments:
            result_segments.append(Segment(
                start=seg.start,
                end=seg.end,
                text=seg.text.strip()
            ))
        
        logger.info(f"识别完成，共 {len(result_segments)} 个片段")
        return TranscriptResult(
            video_info=video_info,
            segments=result_segments
        )
        
    except Exception as e:
        raise TranscriptionError(f"语音识别失败: {str(e)}") from e