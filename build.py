#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
JMeowKit - Build Script
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
from datetime import datetime

# 版本号
VERSION = "1.0.0"

def run_command(cmd, cwd=None):
    """运行命令"""
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd)
    return result.returncode == 0

def clean_directory(path):
    """清理目录"""
    if path.exists():
        print(f"Cleaning {path}...")
        shutil.rmtree(path)
    else:
        print(f"{path} not found")

def create_zip(source_dir, output_zip):
    """创建ZIP压缩包"""
    print(f"Creating ZIP archive: {output_zip}")
    shutil.make_archive(output_zip.with_suffix(''), 'zip', source_dir)

def main():
    print("\n" + "=" * 50)
    print("  JMeowKit - Build Script")
    print("=" * 50)
    print(f"\nMode: Directory + Single EXE")
    print(f"Version: {VERSION}\n")

    # 获取项目根目录
    project_root = Path(__file__).parent
    os.chdir(project_root)

    # 创建时间戳
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    history_dir = project_root / "build-history" / timestamp

    print(f"Build history: {history_dir}\n")

    # 1. 检查PyInstaller
    print("[1/7] Checking PyInstaller...")
    if not run_command("pip show pyinstaller"):
        print("Installing PyInstaller...")
        if not run_command("pip install pyinstaller"):
            print("ERROR: Failed to install PyInstaller")
            return 1

    # 2. 清理dist目录
    print("\n[2/7] Cleaning dist directory...")
    clean_directory(project_root / "dist")

    # 3. 清理build目录
    print("\n[3/7] Cleaning build directory...")
    clean_directory(project_root / "build")

    # 4. 打包文件夹模式
    print("\n[4/7] Building directory mode (fast startup)...\n")
    if not run_command("pyinstaller jmeow-kit-dir.spec --clean --noconfirm"):
        print("\nERROR: Directory mode build failed!")
        return 1

    # 5. 打包单文件模式
    print("\n[5/7] Building single EXE mode (portable)...\n")
    if not run_command("pyinstaller jmeow-kit-onefile.spec --clean --noconfirm"):
        print("\nERROR: Single EXE build failed!")
        return 1

    # 6. 创建ZIP压缩包
    print("\n[6/7] Creating ZIP archive...")
    dist_dir = project_root / "dist"
    dir_mode = dist_dir / f"JMeowKit自媒体助手-{VERSION}"
    zip_output = dist_dir / f"JMeowKit-{VERSION}"

    if dir_mode.exists():
        create_zip(dir_mode, zip_output)
    else:
        print(f"WARNING: Directory mode not found: {dir_mode}")

    # 7. 保存到历史目录
    print("\n[7/7] Saving to history...")
    history_dir.mkdir(parents=True, exist_ok=True)
    history_dist = history_dir / "dist"

    if dist_dir.exists():
        shutil.copytree(dist_dir, history_dist)
        print(f"Saved to: {history_dist}")

    # 显示结果
    print("\n" + "=" * 50)
    print("Build Complete!")
    print("=" * 50)
    print(f"\nOutput:")
    print(f"  Directory mode: dist/JMeowKit自媒体助手-{VERSION}/ (fast startup)")
    print(f"  Single EXE: dist/JMeowKit自媒体助手-{VERSION}.exe (portable)")
    print(f"  ZIP archive: dist/JMeowKit-{VERSION}.zip")
    print(f"\nUsage:")
    print(f"  Directory mode: Run exe in the folder")
    print(f"  Single EXE: Run the exe file directly")
    print(f"\nHistory: {history_dir}\n")

    return 0

if __name__ == "__main__":
    sys.exit(main())
