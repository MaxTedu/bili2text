from pathlib import Path
from typing import List
import re


BV_REGEX = re.compile(r"BV[a-zA-Z0-9]{10}")
PAGE_REGEX = re.compile(r"[?&]p=(\d+)")


def extract_video_info(url_or_bvid: str) -> dict:
    bvid_match = BV_REGEX.search(url_or_bvid)
    if bvid_match:
        bvid = bvid_match.group()
    else:
        bvid = url_or_bvid.strip().strip('/')
    
    page_match = PAGE_REGEX.search(url_or_bvid)
    page = int(page_match.group(1)) if page_match else 1
    
    return {"bvid": bvid, "page": page}


def format_timestamp(seconds: float) -> str:
    total_seconds = int(seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def clean_temp_files(directory: Path) -> None:
    if directory.exists():
        for file in directory.glob("*"):
            if file.is_file():
                file.unlink()