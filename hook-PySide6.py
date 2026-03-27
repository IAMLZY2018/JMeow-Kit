# -*- coding: utf-8 -*-
"""
PyInstaller hook for PySide6
解决DLL加载问题
"""

from PyInstaller.utils.hooks import collect_dynamic_libs, collect_data_files

# 收集所有动态库
datas = collect_data_files('PySide6')
binaries = collect_dynamic_libs('PySide6')

# 隐藏导入
hiddenimports = [
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'PySide6.QtNetwork',
]
