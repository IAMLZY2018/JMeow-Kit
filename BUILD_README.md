# JMeowKit短视频助手 - 打包说明

## 打包方式

### 方式1：目录模式（默认，推荐）
- **优点**：稳定可靠，无DLL问题
- **输出**：`dist\JMeowKit短视频助手\` 文件夹
- **使用**：直接运行文件夹中的exe

### 方式2：安装包模式（需要NSIS）
- **优点**：专业安装体验，自动创建快捷方式
- **输出**：`dist\JMeowKit短视频助手-Setup-v1.0.0.exe`
- **使用**：运行安装包，按向导安装

### 方式3：自解压包（需要7-Zip）
- **优点**：简单方便，无需安装NSIS
- **输出**：`dist\JMeowKit短视频助手-Setup.exe`
- **使用**：运行自解压包，选择解压路径

## 安装NSIS

### 自动安装
运行 `install-nsis.bat`，脚本会自动下载并安装NSIS。

### 手动安装
1. 访问官网：https://nsis.sourceforge.io/Download
2. 下载最新版本（推荐3.09或更高）
3. 运行安装程序
4. 使用默认设置完成安装

## 打包步骤

### 快速打包（推荐）
```bash
build.bat
```
脚本会自动：
1. 检查并安装PyInstaller
2. 打包目录模式
3. 复制资源文件
4. 创建安装包（如果安装了NSIS或7-Zip）
5. 保存到历史目录

### 仅创建安装包
```bash
build-installer.bat
```

## 输出文件

```
dist/
├── JMeowKit短视频助手/                    # 目录版本（始终生成）
│   ├── JMeowKit短视频助手.exe            # 主程序
│   ├── _internal/                        # 依赖文件
│   └── public/pic/wx.png                 # 客服二维码
│
├── JMeowKit短视频助手-Setup-v1.0.0.exe   # NSIS安装包（需NSIS）
└── JMeowKit短视频助手-Setup.exe          # 7-Zip自解压包（需7-Zip）
```

## 历史记录

每次打包都会保存到 `build-history/时间戳/` 目录，方便版本管理。

## 常见问题

### Q: 为什么推荐目录模式？
A: 目录模式将所有依赖文件放在文件夹中，避免了单文件模式的DLL加载问题，更加稳定可靠。

### Q: 必须安装NSIS吗？
A: 不是必须的。如果不安装NSIS：
- 仍可使用目录模式
- 如果安装了7-Zip，可创建自解压包
- NSIS提供更专业的安装体验

### Q: 如何验证NSIS安装？
A: 运行命令 `makensis /VERSION`，如果显示版本号则安装成功。

### Q: 打包后程序无法运行？
A: 使用目录模式，运行 `dist\JMeowKit短视频助手\JMeowKit短视频助手.exe`

## 推荐工具

- **NSIS**：专业安装包制作工具
- **7-Zip**：压缩工具，可创建自解压包
- **Inno Setup**：另一个优秀的安装包工具（可选）

## 版本管理

建议在打包前更新版本号：
1. 修改 `jmeow-kit-dir.spec` 中的版本信息
2. 修改 `installer.nsi` 中的 `APP_VERSION`
3. 运行 `build.bat` 打包
