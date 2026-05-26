from pathlib import Path
from typing import Optional
import yt_dlp
from loguru import logger
from ..config import TEMP_DIR
from .models import VideoInfo


class AudioExtractionError(Exception):
    pass


def extract_audio(video_info: VideoInfo, cookie_path: Optional[Path] = None) -> Path:
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    
    output_template = str(TEMP_DIR / f"{video_info.bvid}_%(id)s.%(ext)s")
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': output_template,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
        }],
        'quiet': True,
        'no_warnings': True,
    }
    
    if cookie_path and cookie_path.exists():
        ydl_opts['cookiefile'] = str(cookie_path)
        logger.info(f"使用 Cookie 文件: {cookie_path}")
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(
                f"https://www.bilibili.com/video/{video_info.bvid}",
                download=True
            )
            
            if info is None:
                raise AudioExtractionError("视频信息获取失败")
            
            title = info.get('title', video_info.bvid)
            video_info.title = title
            
            audio_files = list(TEMP_DIR.glob(f"{video_info.bvid}*.wav"))
            if not audio_files:
                raise AudioExtractionError("音频文件提取失败")
            
            return audio_files[0]
            
    except yt_dlp.utils.DownloadError as e:
        error_msg = str(e)
        if 'video is private' in error_msg.lower():
            raise AudioExtractionError("视频不存在或已被删除") from e
        elif 'rate limit' in error_msg.lower() or 'too many requests' in error_msg.lower():
            raise AudioExtractionError("请求过于频繁，请稍后再试或添加 Cookie") from e
        elif 'login' in error_msg.lower() or 'cookie' in error_msg.lower():
            raise AudioExtractionError("视频需要登录，请提供 Cookie 文件") from e
        else:
            raise AudioExtractionError(f"视频下载失败: {error_msg}") from e
    except Exception as e:
        raise AudioExtractionError(f"音频提取异常: {str(e)}") from e