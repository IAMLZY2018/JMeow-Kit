# JMeow Kit 自媒体助手

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/Python-3.8+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

**为自媒体创作者打造的一站式工具集**

[功能特点](#功能特点) • [快速开始](#快速开始) • [使用指南](#使用指南) • [配置说明](#配置说明)

</div>

---

## 📖 项目简介

JMeow Kit 是一款专为自媒体创作者设计的桌面应用程序，集成了抖音评论采集、多平台视频下载、视频/音频转文字等实用功能，帮助创作者提高工作效率。

## ✨ 功能特点
![img.png](public/pic/img.png)
![img.png](public/pic/img_1.png)
![img.png](public/pic/img_2.png)
### 🎯 抖音评论采集
- 支持抖音视频和图文链接
- 自动提取分享链接中的URL
- 可选择是否采集子评论（回复）
- 支持无头浏览器模式
- 多种输出格式：CSV、Excel、JSON
- 实时显示采集进度和统计信息

### 📥 多平台视频下载
支持 **20+ 主流平台**：
- 抖音、快手、B站、小红书、微博
- 西瓜视频、微视、皮皮虾、虎牙、AcFun
- 好看视频、Twitter、美拍、皮皮搞笑
- 最右、梨视频、绿洲、六房间
- 全民小视频、新片场、抖拍 等

功能亮点：
- 解析分享链接获取视频信息
- 显示视频标题、作者、封面
- 支持视频下载和图集下载
- 实时下载进度显示

### 🎙️ 视频/音频转文字
- 支持多种格式：mp4, mkv, mov, avi, mp3, wav, m4a 等
- 使用 **faster-whisper** 进行高质量语音识别
- 支持 **GPU 加速**（CUDA）
- 多种模型大小：tiny, base, small, medium, large
- 自动语言检测（中文、英文、日文等）
- 繁简中文自动转换
- 输出格式：纯文本、SRT字幕
- 支持批量处理

## 🚀 快速开始

### 环境要求

**最低要求**：
- Windows 10/11
- Python 3.8+（开发环境）
- 4GB RAM
- 2GB 磁盘空间

**推荐配置**：
- NVIDIA GPU（支持CUDA）
- 8GB+ RAM
- 5GB+ 磁盘空间

### 安装依赖

```bash
# 安装基础依赖
pip install -r requirements.txt

# 安装 PyTorch GPU 版本（推荐，用于语音识别加速）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 运行程序

```bash
python main.py
```

## 📚 使用指南

### 1. 抖音评论采集

1. 打开应用，选择「抖音评论采集」页面
2. 粘贴抖音视频或图文分享链接
3. 配置采集选项：
   - 是否采集子评论
   - 输出格式（CSV/Excel/JSON）
   - 是否使用无头模式
4. 点击「开始采集」按钮
5. 查看实时进度和统计信息
6. 采集完成后，在输出目录查看结果

### 2. 视频下载

1. 选择「下载工具」页面
2. 粘贴视频分享链接（支持20+平台）
3. 点击「解析」按钮
4. 查看视频信息（标题、作者、封面）
5. 选择下载视频或图集
6. 查看下载进度

### 3. 视频/音频转文字

1. 选择「文案识别」页面
2. 添加视频或音频文件（支持批量）
3. 配置转写选项：
   - 模型大小（tiny/base/small/medium/large）
   - 是否使用 GPU 加速
   - 语言选择（自动检测/中文/英文等）
   - 输出格式（文本/SRT字幕）
4. 点击「开始转写」按钮
5. 查看转写进度和结果

## ⚙️ 配置说明

配置文件：`config.json`

```json
{
  "SCROLL_STEPS": 2,           // 滚动步数
  "SCROLL_DELTA": 500,         // 滚动距离
  "SCROLL_JITTER": 50,         // 滚动抖动
  "SCROLL_PAUSE": 0.6,         // 滚动暂停时间
  "NO_GROWTH_LIMIT": 3,        // 无增长限制
  "EDGE_PATH": "...",          // Edge浏览器路径
  "DEBUG_PORT": 9222,          // 调试端口
  "USER_DATA_DIR": "...",      // 用户数据目录
  "COLLECT_MODE": "fast",      // 采集模式（fast/complete）
  "EXPAND_REPLIES": true,      // 展开回复
  "OUTPUT_DIR": "...",         // 输出目录
  "OUTPUT_FORMAT": "json",     // 输出格式
  "COLLECT_REPLIES": false,    // 采集子评论
  "HEADLESS": true,            // 无头模式
  "TRANSCRIPTION": {           // 转写配置
    "USE_GPU": false,          // 使用GPU加速
    "MODEL_SIZE": "base",      // 模型大小
    "LANGUAGE": "自动",        // 语言选择
    "OUTPUT_FORMAT": "txt"     // 输出格式
  }
}
```

## 📦 打包发布

### 使用打包脚本

```bash
python build.py
```

### 手动打包

```bash
# 目录模式（启动快，推荐）
pyinstaller jmeow-kit-dir.spec --clean --noconfirm

# 单文件模式（便携）
pyinstaller jmeow-kit-onefile.spec --clean --noconfirm
```

### 打包结果

- **目录模式**：`dist/JMeowKit自媒体助手-1.0.0/`（启动快，推荐）
- **单文件模式**：`dist/JMeowKit自媒体助手-1.0.0.exe`（便携）
- **ZIP压缩包**：`dist/JMeowKit-1.0.0.zip`

## 🛠️ 技术栈

### 核心技术
- **Python** - 编程语言
- **PySide6 (Qt6)** - GUI框架
- **asyncio/QThread** - 异步和多线程处理

### 主要依赖
- **httpx/aiohttp** - 异步HTTP客户端
- **faster-whisper** - 语音识别
- **torch/torchaudio** - 深度学习框架
- **fake-useragent** - 用户代理伪装
- **lxml/parsel** - 网页数据提取
- **opencc** - 繁简中文转换
- **pyinstaller** - 打包工具

## 📁 项目结构

```
jmeow-kit/
├── main.py                    # 主程序入口
├── config.json                # 全局配置文件
├── requirements.txt           # 依赖列表
├── ui/                        # 用户界面模块
│   ├── main_window.py         # 主窗口
│   ├── douyin_tool_page.py    # 抖音评论采集页面
│   ├── short_video_tool_page.py  # 视频下载工具页面
│   └── transcription_tool_page.py  # 语音转文字页面
├── dy/                        # 抖音相关功能
│   └── comment/               # 评论采集模块
├── video/                     # 视频解析模块
│   └── parser/                # 多平台解析器
├── transcription_service.py   # 语音转文字服务
├── ffmpeg_manager.py          # FFmpeg管理器
└── build.py                   # 打包脚本
```

## 🎨 界面设计

采用 **Apple HIG + Modern SaaS** 设计风格：
- 无边框窗口设计
- 自定义标题栏
- 圆角窗口效果
- 现代化配色方案
- 响应式布局
- 实时进度反馈

## 🌟 特色亮点

1. **一站式工具集** - 集成多个自媒体常用工具
2. **多平台支持** - 支持20+视频平台解析下载
3. **AI语音识别** - 使用Whisper模型进行高质量转写
4. **GPU加速** - 支持CUDA加速，大幅提升处理速度
5. **用户友好** - 现代化界面，操作简单直观
6. **自动化程度高** - 自动下载FFmpeg，自动检测GPU
7. **灵活配置** - 丰富的配置选项满足不同需求
8. **打包便捷** - 支持目录和单文件两种打包方式

## 📝 开发计划

- [ ] 支持更多视频平台
- [ ] 添加视频编辑功能
- [ ] 支持批量评论采集
- [ ] 添加数据分析功能
- [ ] 支持自定义主题

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

本项目木兰宽松许可证。

---

<div align="center">

**如果这个项目对你有帮助，请给一个 ⭐️ Star 支持一下！**

Made with ❤️ by JMeow Kit Team

</div>
