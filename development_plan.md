# Bilibili 视频转文字 — 开发计划 (Development Plan)

> **版本**: v1.0\
> **范围**: 音频提取 → 语音识别 → 文字稿输出（含时间戳）。AI 总结不在本计划内。\
> **执行原则**: 模块化编码，每完成一个模块即可独立测试。

***

## 一、技术栈

| 模块       | 选型                   | 说明                                                      |
| -------- | -------------------- | ------------------------------------------------------- |
| 环境       | `uv` + `venv`        | 隔离依赖，执行前确保 `.venv` 已激活                                  |
| 音频提取     | `yt-dlp`             | 直接提取音频流（`-x --audio-format wav`），处理完自动删临时文件             |
| 语音识别（中文） | `faster-whisper`     | CPU 友好，支持 `int8` 量化；从 ModelScope 拉取 `base` 或 `small` 模型 |
| 交互层      | `typer` + `rich`     | 精致 CLI：彩色输出、进度条、结果面板                                    |
| 辅助库      | `loguru`, `pydantic` | 日志 + 数据模型校验                                             |

***

## 二、项目结构

```
bili2text/
├── requirement.txt
├── README.md
├── main.py                  # CLI 统一入口
├── config.py                # 配置：模型路径、临时目录、输出目录
├── core/
│   ├── __init__.py
│   ├── audio_extractor.py   # 封装 yt-dlp：输入链接 → 输出音频文件路径
│   ├── transcriber.py       # 封装 faster-whisper：输入音频 → 输出 TranscriptResult
│   ├── models.py            # 数据模型：VideoInfo, Segment, TranscriptResult
│   └── utils.py             # BV 号解析、时间戳格式化、清理临时文件
└── assets/
    ├── models/              # faster-whisper 模型本地缓存
    └── temp/                # 临时音频（处理完自动清理）
```

***

## 三、分阶段开发计划

### Phase 1：项目骨架搭建

1. `uv venv `  创建虚拟环境并激活。
2. 编写 `requirement.txt`，声明所有依赖（`yt-dlp`, `faster-whisper`, `modelscope`, `typer`, `rich`, `loguru`, `pydantic`）。
3. `uv pip install.` 安装依赖，验证环境无报错。
4. 创建目录结构和空文件。

**验收标准**: `python -c "import typer, faster_whisper, yt_dlp, rich; print('ok')"` 无报错。

***

### Phase 2：工具函数与数据模型

实现 `core/models.py` 和 `core/utils.py`：

- **BV 号解析函数**: 兼容纯 BV 号、完整 URL（自动提取 BV、识别 `?p=2` 分P参数）。
- **时间戳格式化**: `seconds → MM:SS` 或 `HH:MM:SS`。
- **数据模型**:
  - `VideoInfo`: bvid, title, page
  - `Segment`: start, end, text
  - `TranscriptResult`: segments 列表，提供 `to_markdown()` 和 `save(filepath)` 方法。
- **临时文件清理**: 转写完成后自动删除 `assets/temp/` 下的音频文件。

**验收标准**: 单元测试通过（可写简单 assert 测试解析函数和格式化函数）。

***

### Phase 3：音频提取模块

实现 `core/audio_extractor.py`：

- 封装 `yt_dlp.YoutubeDL`，配置如下关键参数：
  - `format: "bestaudio/best"`
  - `outtmpl`: 输出到 `assets/temp/` 目录，文件名含 BV 号避免冲突。
  - `postprocessors`: `[{"key": "FFmpegExtractAudio", "preferredcodec": "wav"}]`
  - `quiet: True`
- 暴露函数 `extract_audio(video_info: VideoInfo) → Path`。
- **异常处理**: 视频不存在、地区限制、需要登录时给出清晰的中文错误提示。

**验收标准**: 给定一个 B 站视频链接，能在 `assets/temp/` 下生成 `.wav` 文件，且文件可正常播放。

***

### Phase 4：语音识别模块

实现 `core/transcriber.py`：

- 封装 `faster_whisper.WhisperModel`：
  - 模型大小优先选 `"base"`（中文场景够用，下载快、CPU 推理快）。
  - `device="cpu"`, `compute_type="int8"`（确保 AMD 显卡也能流畅 CPU 推理）。
- **模型下载路径**: 通过 ModelScope 下载，缓存到 `assets/models/`。首次运行时自动下载，后续复用。
- 暴露函数 `transcribe(audio_path: Path) → TranscriptResult`。
- 调用 `model.transcribe()` 时指定 `language="zh"` 提升中文准确率。
- 将结果组装为 `List[Segment]` 并返回 `TranscriptResult`。

**验收标准**: 输入一段中文音频，输出带时间戳的文本片段列表，内容与音频基本一致。

***

### Phase 5：CLI 集成与精致输出

实现 `main.py`（唯一入口）：

- 使用 `typer` 定义命令 `bili2text`。
- 参数：
  - `url`: 视频链接（必填）
  - `--output, -o`: 输出目录，默认 `./output/`
  - `--no-timestamp`: 输出纯文本，不带时间戳
  - `--keep-audio`: 保留临时音频（默认自动清理）
- **精致 CLI 展现**：
  - `rich.progress` 进度条：分「解析链接 → 提取音频 → 加载模型 → 语音识别 → 保存文件」多步展示。
  - `rich.panel` / `rich.table`：最终用绿色面板展示结果（视频标题、段落数、输出路径、耗时）。
  - 错误用红色面板提示，带清晰中文说明（如"视频不存在或需要登录 Cookie"）。
- 执行流程：解析链接 → 提取音频 → 语音识别 → 保存 Markdown → 清理临时文件。

**验收标准**:

- `bili2text "https://..."` 成功生成 `.md` 文件，终端有完整进度条和结果面板。

***

### Phase 6：收尾与验证

1. **README.md**: 写清楚安装步骤（uv 创建环境、安装、运行）、使用示例、常见问题。
2. **边界情况测试**:
   - 多 P 视频（`?p=2`）
   - 纯 BV 号输入
   - 失效/私密视频（报错提示）
   - 长视频（>30 分钟，确认内存不爆炸）
3. **清理**: 确保所有临时音频文件在成功或失败后都被删除。
4. 测试视频（40min）：<https://www.bilibili.com/video/BV1LRG76kEHL>

***

## 四、关键配置参考

```python
# config.py 核心项
TEMP_DIR = Path("assets/temp")          # 音频临时目录
MODEL_DIR = Path("assets/models")       # 模型缓存目录
OUTPUT_DIR = Path("output")             # 结果输出目录
MODEL_SIZE = "base"                     # faster-whisper 模型尺寸
DEVICE = "cpu"                          # 固定 CPU 推理
COMPUTE_TYPE = "int8"                   # int8 量化加速
```

***

## 五、使用示例（目标形态）

```bash
# 激活环境
.venv\Scripts\activate

# 使用
python main.py "BV1xx411c7mD" --output ./output
# → 终端展示进度条 → 生成 output/视频标题.md → 绿色结果面板

# 纯文本模式（无时间戳）
python main.py "BV1xx411c7mD" --no-timestamp
```

***

## 六、风险与应对

| 风险                   | 应对                                              |
| -------------------- | ----------------------------------------------- |
| yt-dlp 被 B 站风控       | 支持用户传入 Cookie 文件路径；提示用户登录后导出 Cookie             |
| faster-whisper 首次下载慢 | 默认走 ModelScope；文档中提供手动下载放置到 `assets/models` 的教程 |
| CPU 推理长视频过慢          | 默认 `base` 模型；文档注明这是本地轻量方案的取舍                    |
| 中文识别准确率不足            | `language="zh"` 强制指定；文档建议对白清晰、无嘈杂背景的视频效果最佳      |

***

## 七、开发顺序速查

1. 骨架 → 2. 模型/工具 → 3. 音频提取 → 4. 语音识别 → 5. CLI → 6. 测试收尾

**每完成一个 Phase，即可独立运行测试验证，不要跳过。**
