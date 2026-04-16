# JMeow Kit - 打包说明

## 打包前准备

### 1. 安装所有依赖
在打包前，必须先安装所有需要的依赖：

```bash
# 安装基础依赖
pip install -r requirements.txt

# 安装PyTorch GPU版本（推荐）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# 或安装PyTorch CPU版本
# pip install torch torchvision torchaudio

# 安装faster-whisper
pip install faster-whisper
```

### 2. 验证依赖安装
运行以下命令验证所有依赖是否正确安装：

```bash
python -c "import torch; print('PyTorch:', torch.__version__)"
python -c "import faster_whisper; print('faster-whisper已安装')"
```

## 打包步骤

### 方式一：使用打包脚本（推荐）
```bash
python build.py
```

### 方式二：手动打包
```bash
# 清理旧的打包文件
rm -rf build dist

# 打包目录模式（推荐，启动快）
pyinstaller jmeow-kit-dir.spec --clean --noconfirm

# 或打包单文件模式（便携，首次启动慢）
pyinstaller jmeow-kit-onefile.spec --clean --noconfirm
```

## 打包结果

打包完成后，在 `dist/` 目录下会生成：

1. **目录模式**（推荐）
   - `JMeowKit自媒体助手-1.0.0/` - 包含exe和所有依赖
   - 启动速度快，适合日常使用

2. **单文件模式**
   - `JMeowKit自媒体助手-1.0.0.exe` - 单个可执行文件
   - 便携，适合分发，首次启动较慢

3. **ZIP压缩包**
   - `JMeowKit-1.0.0.zip` - 目录模式的压缩包
   - 方便分发和备份

## 重要说明

### 关于Python环境
- ✅ 打包后的程序**自带Python运行时**
- ✅ 用户**无需安装Python**即可运行
- ✅ 所有依赖都会打包进程序中

### 关于依赖大小
由于包含PyTorch和faster-whisper，打包后的程序会比较大：
- 目录模式：约 2-3 GB
- 单文件模式：约 1-2 GB

### 关于GPU支持
- 如果在安装PyTorch时使用了GPU版本，打包后的程序将支持GPU加速
- 如果用户电脑没有NVIDIA GPU，程序会自动降级到CPU模式

## 常见问题

### Q: 打包后程序体积太大怎么办？
A: 可以考虑：
1. 使用CPU版本的PyTorch（体积更小）
2. 只打包必需的模型（tiny/base）
3. 让用户自行下载模型

### Q: 打包后缺少某些依赖？
A: 检查 `jmeow-kit-dir.spec` 文件中的 `hiddenimports` 列表，添加缺失的模块。

### Q: 打包后程序无法启动？
A: 
1. 检查是否所有依赖都已安装
2. 查看打包日志中的错误信息
3. 尝试在开发环境运行 `python main.py` 确认程序正常

## 分发建议

1. **推荐分发方式**：ZIP压缩包（目录模式）
   - 解压后直接运行，无需安装
   - 启动速度快
   - 包含所有依赖

2. **便携版本**：单文件EXE
   - 适合U盘携带
   - 首次启动需要解压，较慢

3. **安装包**：可使用 Inno Setup 等工具制作安装程序
   - 更专业的分发方式
   - 可以创建桌面快捷方式等
