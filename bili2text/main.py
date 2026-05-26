import sys
import io
import os

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    os.environ["PYTHONIOENCODING"] = "utf-8"

import time
from pathlib import Path
from typing import Optional
import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.panel import Panel
from rich.table import Table
from loguru import logger
from bili2text.config import OUTPUT_DIR, TEMP_DIR
from bili2text.core.models import VideoInfo
from bili2text.core.utils import extract_video_info, clean_temp_files
from bili2text.core.audio_extractor import extract_audio, AudioExtractionError
from bili2text.core.transcriber import transcribe, TranscriptionError

logger.remove()

app = typer.Typer(
    help="Bilibili 视频转文字工具 - 将 B 站视频转换为带时间戳的文字稿",
    add_completion=False,
)
console = Console(force_terminal=True)


class ExecutionTimer:
    def __init__(self):
        self.start = time.time()
    
    def elapsed(self) -> float:
        return time.time() - self.start


@app.command()
def main(
    url: str = typer.Argument(..., help="B 站视频链接或 BV 号"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="输出目录路径"),
    no_timestamp: bool = typer.Option(False, "--no-timestamp", help="输出纯文本，不带时间戳"),
    keep_audio: bool = typer.Option(False, "--keep-audio", help="保留临时音频文件"),
    cookie: Optional[Path] = typer.Option(None, "--cookie", help="Cookie 文件路径（用于需要登录的视频）"),
):
    timer = ExecutionTimer()
    output_dir = output or OUTPUT_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    audio_path: Optional[Path] = None
    
    steps = [
        "解析链接",
        "提取音频",
        "加载模型",
        "语音识别",
        "保存文件",
    ]
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("[cyan]处理中...", total=len(steps))
            
            progress.update(task, description=f"[cyan]步骤 1/{len(steps)}: {steps[0]}")
            video_data = extract_video_info(url)
            video_info = VideoInfo(
                bvid=video_data["bvid"],
                title="",
                page=video_data["page"],
            )
            progress.update(task, advance=1)
            
            progress.update(task, description=f"[cyan]步骤 2/{len(steps)}: {steps[1]}")
            audio_path = extract_audio(video_info, cookie)
            progress.update(task, advance=1)
            
            progress.update(task, description=f"[cyan]步骤 3/{len(steps)}: {steps[2]}")
            progress.update(task, advance=1)
            
            progress.update(task, description=f"[cyan]步骤 4/{len(steps)}: {steps[3]}")
            result = transcribe(audio_path, video_info)
            progress.update(task, advance=1)
            
            progress.update(task, description=f"[cyan]步骤 5/{len(steps)}: {steps[4]}")
            safe_title = "".join(c if c.isalnum() or c in " -_" else "_" for c in result.video_info.title[:50])
            if result.video_info.page > 1:
                safe_title += f"_P{result.video_info.page}"
            output_file = output_dir / f"{safe_title}.md"
            result.save(output_file, include_timestamp=not no_timestamp)
            progress.update(task, advance=1)
        
        elapsed = timer.elapsed()
        
        if not keep_audio and audio_path and audio_path.exists():
            audio_path.unlink()
        
        table = Table(title="处理完成", show_header=False, box=None)
        table.add_column(style="green")
        table.add_row(f"视频标题: {result.video_info.title}")
        table.add_row(f"段落数量: {len(result.segments)}")
        table.add_row(f"输出路径: {output_file}")
        table.add_row(f"总耗时: {elapsed:.1f} 秒")
        
        console.print(Panel(table, title="[bold green]成功[/bold green]", border_style="green"))
        
    except AudioExtractionError as e:
        console.print(Panel(f"[bold red]音频提取失败[/bold red]\n\n{str(e)}", title="[bold red]错误[/bold red]", border_style="red"))
        raise typer.Exit(1)
    except TranscriptionError as e:
        console.print(Panel(f"[bold red]语音识别失败[/bold red]\n\n{str(e)}", title="[bold red]错误[/bold red]", border_style="red"))
        raise typer.Exit(1)
    except Exception as e:
        console.print(Panel(f"[bold red]未知错误[/bold red]\n\n{str(e)}", title="[bold red]错误[/bold red]", border_style="red"))
        raise typer.Exit(1)
    finally:
        if not keep_audio:
            clean_temp_files(TEMP_DIR)


if __name__ == "__main__":
    app()