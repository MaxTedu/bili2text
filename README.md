# Bilibili 视频转文字工具

将 Bilibili 视频转换为带时间戳的文字稿。

## 安装

### 本地安装
```bash
# 创建虚拟环境
uv venv

# 激活虚拟环境
.venv\Scripts\activate

# 安装依赖
uv pip install -r requirement.txt
```

### Google Colab / GPU 环境安装
```bash
# 克隆项目
!git clone https://github.com/你的用户名/bili2text.git
%cd bili2text

# 安装依赖（会自动使用 GPU）
!pip install -r requirement.txt
```

## 使用

```bash
# 基本用法（视频链接或 BV 号均可）
python main.py "https://www.bilibili.com/video/BV1xx411c7mD"

# 指定输出目录
python main.py "BV1xx411c7mD" --output ./output

# 纯文本模式（无时间戳）
python main.py "BV1xx411c7mD" --no-timestamp

# 保留临时音频文件
python main.py "BV1xx411c7mD" --keep-audio

# 使用 Cookie（用于需要登录的视频）
python main.py "BV1xx411c7mD" --cookie ./cookies.txt
```

## GPU 加速说明

程序会自动检测环境：
- **有 NVIDIA GPU**: 自动使用 CUDA + float16 加速（快 10-20 倍）
- **无 GPU / AMD 显卡**: 自动回退到 CPU + int8（兼容所有设备）

首次在 GPU 环境运行会自动下载模型到 `assets/models/` 目录。

## 参数说明

| 参数               | 说明                     |
| ---------------- | ---------------------- |
| `url`            | B 站视频链接或 BV 号（必填）      |
| `--output`, `-o` | 输出目录，默认 `./output/`    |
| `--no-timestamp` | 输出纯文本，不带时间戳            |
| `--keep-audio`   | 保留临时音频文件               |
| `--cookie`       | Cookie 文件路径（用于需要登录的视频） |

## 项目结构

```
bili2text/
├── requirement.txt
├── main.py                  # CLI 统一入口
├── config.py                # 配置（自动检测 GPU/CPU）
├── core/
│   ├── models.py            # 数据模型
│   ├── utils.py             # 工具函数
│   ├── audio_extractor.py   # 音频提取
│   └── transcriber.py       # 语音识别
└── assets/
    ├── models/              # faster-whisper 模型缓存
    └── temp/                # 临时音频
```

## 发布到 GitHub

1. 创建 GitHub 仓库
2. 推送代码（注意：不要推送 `assets/models/` 目录，会被 `.gitignore` 忽略）
3. 在 Colab 中克隆使用

## 常见问题

**Q: 视频需要登录怎么办？**\
A: 使用 `--cookie` 参数提供 Cookie 文件。在浏览器登录 B 站后，导出 Cookie 并保存为文本文件。

**Q: 首次运行很慢？**\
A: 首次运行会自动下载 faster-whisper 模型，后续运行会复用。

**Q: 中文识别不准？**\
A: 确保音频清晰、无嘈杂背景。本工具默认使用 `small` 模型，适合中文场景。如需更高准确率，可考虑 `medium` 模型（需要更多资源）。

**Q: AMD 显卡能用 GPU 加速吗？**\
A: 目前 faster-whisper 仅支持 NVIDIA CUDA。AMD 显卡用户请使用 CPU 版本（会自动兼容）。