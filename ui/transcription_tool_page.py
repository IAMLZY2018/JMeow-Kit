# -*- coding: utf-8 -*-
"""
视频/音频转文字工具页面 - 现代化SaaS风格
Apple HIG + Modern SaaS 设计
"""
import os
import subprocess
import platform
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QMessageBox, QFileDialog,
    QProgressBar, QComboBox, QCheckBox, QRadioButton, QButtonGroup,
    QFrame, QSizePolicy, QSpacerItem
)
from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtGui import QFont

from transcription_service import TranscriptionService
from ffmpeg_manager import FFmpegManager


class FFmpegDownloadWorker(QThread):
    """ffmpeg 下载工作线程"""
    progress_signal = Signal(str)
    finished_signal = Signal(bool, str)
    
    def __init__(self):
        super().__init__()
        self.ffmpeg_manager = FFmpegManager()
    
    def run(self):
        try:
            success, message = self.ffmpeg_manager.download_ffmpeg(
                progress_callback=self.progress_signal.emit
            )
            
            if success:
                # 添加到 PATH
                self.ffmpeg_manager.add_to_path()
            
            self.finished_signal.emit(success, message)
        except Exception as e:
            self.finished_signal.emit(False, f"下载失败: {str(e)}")


class InstallWorker(QThread):
    """安装工作线程"""
    progress_signal = Signal(str)
    finished_signal = Signal(bool, str)
    
    def __init__(self, title: str, command: list):
        super().__init__()
        self.title = title
        self.command = command
    
    def run(self):
        try:
            self.progress_signal.emit(f"⏳ {self.title}...")
            
            process = subprocess.Popen(
                self.command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            
            for line in process.stdout:
                self.progress_signal.emit(line.rstrip())
            
            process.wait()
            
            if process.returncode == 0:
                self.finished_signal.emit(True, f"{self.title} 安装成功")
            else:
                self.finished_signal.emit(False, f"{self.title} 安装失败")
        
        except Exception as e:
            self.finished_signal.emit(False, f"安装出错: {str(e)}")


class TranscriptionWorker(QThread):
    """转写工作线程"""
    progress_signal = Signal(str)
    file_progress_signal = Signal(str)
    finished_signal = Signal(bool, str, list)
    
    def __init__(self, service, input_path, output_dir, model_size, 
                 use_gpu, language, output_format, is_batch=False):
        super().__init__()
        self.service = service
        self.input_path = input_path
        self.output_dir = output_dir
        self.model_size = model_size
        self.use_gpu = use_gpu
        self.language = language
        self.output_format = output_format
        self.is_batch = is_batch
    
    def run(self):
        try:
            if self.is_batch:
                success, msg, output_files = self.service.process_directory(
                    self.input_path, self.output_dir,
                    self.model_size, self.use_gpu,
                    self.language, self.output_format,
                    progress_callback=self.progress_signal.emit,
                    file_progress_callback=self.file_progress_signal.emit
                )
            else:
                success, msg, output_files = self.service.process_file(
                    self.input_path, self.output_dir,
                    self.model_size, self.use_gpu,
                    self.language, self.output_format,
                    progress_callback=self.progress_signal.emit
                )
            
            self.finished_signal.emit(success, msg, output_files)
        except Exception as e:
            self.finished_signal.emit(False, str(e), [])


class DependencyItem(QWidget):
    """依赖项组件"""
    
    def __init__(self, name, installed=False, critical=False, parent=None):
        super().__init__(parent)
        self.name = name
        self.installed = installed
        self.critical = critical
        self.setup_ui()
    
    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 8)
        layout.setSpacing(12)
        
        # 状态图标
        self.status_icon = QLabel("✅" if self.installed else "⚪")
        self.status_icon.setStyleSheet("font-size: 16px;")
        layout.addWidget(self.status_icon)
        
        # 名称
        self.name_label = QLabel(self.name)
        self.name_label.setStyleSheet(f"""
            QLabel {{
                font-size: 14px;
                font-weight: 500;
                color: {'#111827' if self.installed else '#6B7280'};
            }}
        """)
        layout.addWidget(self.name_label)
        
        # 状态文字
        status_text = "已安装" if self.installed else ("必需" if self.critical else "未安装")
        status_color = '#10B981' if self.installed else ('#DC2626' if self.critical else '#9CA3AF')
        status_bg = '#D1FAE5' if self.installed else ('#FEE2E2' if self.critical else '#F3F4F6')
        
        self.status_text = QLabel(status_text)
        self.status_text.setStyleSheet(f"""
            QLabel {{
                font-size: 12px;
                color: {status_color};
                padding: 2px 8px;
                background-color: {status_bg};
                border-radius: 4px;
            }}
        """)
        layout.addWidget(self.status_text)
        
        layout.addStretch()
        
        # 安装按钮
        if not self.installed:
            self.install_btn = QPushButton("安装")
            self.install_btn.setFixedHeight(32)
            # 默认蓝色，critical会在外部设置为红色
            self.install_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3B82F6;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 0 16px;
                    font-size: 13px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: #2563EB;
                }
            """)
            layout.addWidget(self.install_btn)
        else:
            self.install_btn = None
        
        self.setLayout(layout)
        self.setFixedHeight(48)
        
        # 背景
        if self.installed:
            self.setStyleSheet("background-color: #F0FDF4; border-radius: 8px;")
        elif self.critical:
            self.setStyleSheet("background-color: #FEF2F2; border-radius: 8px;")
        else:
            self.setStyleSheet("background-color: #FAFAFA; border-radius: 8px;")


class TranscriptionToolPage(QWidget):
    """视频/音频转文字工具页面 - 现代化SaaS风格"""
    
    def __init__(self):
        super().__init__()
        self.service = TranscriptionService()
        self.worker_thread = None
        self.install_thread = None
        self.ffmpeg_download_thread = None
        self.ffmpeg_manager = FFmpegManager()
        
        # 将 ffmpeg 添加到 PATH
        self.ffmpeg_manager.add_to_path()
        
        # 加载配置
        self.load_config()
        
        self.init_ui()
    
    def load_config(self):
        """加载配置文件"""
        try:
            import json
            config_path = Path(__file__).parent.parent / 'config.json'
            
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.config = config.get('TRANSCRIPTION', {})
            else:
                self.config = {
                    'USE_GPU': True,
                    'MODEL_SIZE': 'base',
                    'LANGUAGE': '自动',
                    'OUTPUT_FORMAT': 'txt'
                }
        except Exception as e:
            print(f"加载配置失败: {str(e)}")
            self.config = {
                'USE_GPU': True,
                'MODEL_SIZE': 'base',
                'LANGUAGE': '自动',
                'OUTPUT_FORMAT': 'txt'
            }
    
    def save_config(self):
        """保存配置文件"""
        try:
            import json
            config_path = Path(__file__).parent.parent / 'config.json'
            
            # 读取现有配置
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            else:
                config = {}
            
            # 更新转写配置
            config['TRANSCRIPTION'] = {
                'USE_GPU': self.gpu_checkbox.isChecked(),
                'MODEL_SIZE': self.model_combo.currentText(),
                'LANGUAGE': self.lang_combo.currentText(),
                'OUTPUT_FORMAT': self.format_combo.currentText()
            }
            
            # 保存配置
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self.append_log("✅ 配置已保存")
        except Exception as e:
            self.append_log(f"❌ 保存配置失败: {str(e)}")
    
    def init_ui(self):
        # 主布局 - 左右分栏
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 设置背景色
        self.setStyleSheet("background-color: #FAFAFA;")
        
        # 左侧面板（40%）
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel, 4)
        
        # 右侧面板（60%）
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel, 6)
        
        # 初始化依赖状态
        self.update_dependencies()
    
    def create_left_panel(self):
        """创建左侧面板"""
        panel = QWidget()
        panel.setStyleSheet("background-color: #FFFFFF;")
        
        layout = QVBoxLayout(panel)
        layout.setSpacing(24)
        layout.setContentsMargins(32, 32, 32, 32)
        
        # 1. 顶部动作栏
        self.create_action_bar(layout)
        
        # 2. 参数配置
        self.create_config_section(layout)
        
        # 3. 进度显示
        self.create_progress_section(layout)
        
        layout.addStretch()
        
        return panel
    
    def create_action_bar(self, parent_layout):
        """创建动作栏"""
        action_layout = QHBoxLayout()
        action_layout.setSpacing(12)
        
        # 主按钮
        self.start_btn = QPushButton("▶  开始转写")
        self.start_btn.setFixedHeight(48)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #6366F1;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 0 32px;
                font-size: 15px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #4F46E5;
            }
            QPushButton:disabled {
                background-color: #C7D2FE;
            }
        """)
        self.start_btn.clicked.connect(self.start_transcription)
        action_layout.addWidget(self.start_btn)
        
        # 停止按钮
        self.stop_btn = QPushButton("停止")
        self.stop_btn.setFixedHeight(48)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #FEE2E2;
                color: #DC2626;
                border: none;
                border-radius: 12px;
                padding: 0 24px;
                font-size: 15px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #FECACA;
            }
            QPushButton:disabled {
                background-color: #F3F4F6;
                color: #9CA3AF;
            }
        """)
        self.stop_btn.clicked.connect(self.stop_transcription)
        action_layout.addWidget(self.stop_btn)
        
        # 清空按钮（幽灵按钮）
        self.clear_btn = QPushButton("清空")
        self.clear_btn.setFixedHeight(48)
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #6B7280;
                border: none;
                font-size: 14px;
            }
            QPushButton:hover {
                color: #111827;
                text-decoration: underline;
            }
        """)
        self.clear_btn.clicked.connect(self.clear_all)
        action_layout.addWidget(self.clear_btn)
        
        action_layout.addStretch()
        parent_layout.addLayout(action_layout)
    
    def create_config_section(self, parent_layout):
        """创建参数配置区"""
        # 标题
        title = QLabel("参数配置")
        title.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: 600;
                color: #111827;
            }
        """)
        parent_layout.addWidget(title)
        
        # 配置容器
        config_widget = QWidget()
        config_layout = QVBoxLayout(config_widget)
        config_layout.setSpacing(20)
        config_layout.setContentsMargins(0, 0, 0, 0)
        
        # 模式选择
        mode_container = QWidget()
        mode_layout = QHBoxLayout(mode_container)
        mode_layout.setContentsMargins(0, 0, 0, 0)
        mode_layout.setSpacing(16)
        
        mode_label = QLabel("模式")
        mode_label.setStyleSheet("font-size: 13px; color: #6B7280; font-weight: 500;")
        mode_label.setFixedWidth(60)
        mode_layout.addWidget(mode_label)
        
        self.mode_group = QButtonGroup(self)
        self.single_radio = QRadioButton("单文件")
        self.single_radio.setChecked(True)
        self.batch_radio = QRadioButton("批量")
        self.mode_group.addButton(self.single_radio)
        self.mode_group.addButton(self.batch_radio)
        
        radio_style = """
            QRadioButton {
                font-size: 14px;
                color: #374151;
                spacing: 8px;
            }
            QRadioButton::indicator {
                width: 18px;
                height: 18px;
                border-radius: 9px;
                border: 2px solid #D1D5DB;
            }
            QRadioButton::indicator:checked {
                background-color: #6366F1;
                border: 2px solid #6366F1;
            }
        """
        self.single_radio.setStyleSheet(radio_style)
        self.batch_radio.setStyleSheet(radio_style)
        
        self.single_radio.toggled.connect(self.on_mode_changed)
        mode_layout.addWidget(self.single_radio)
        mode_layout.addWidget(self.batch_radio)
        mode_layout.addStretch()
        
        config_layout.addWidget(mode_container)
        
        # 输入路径
        input_container = self.create_input_row("输入", "选择文件...", True)
        self.file_input = input_container.findChild(QLineEdit, "input_field")
        self.browse_btn = input_container.findChild(QPushButton, "browse_btn")
        self.browse_btn.clicked.connect(self.browse_file)
        config_layout.addWidget(input_container)
        
        # 输出目录
        output_container = self.create_input_row("输出", "默认同目录", True)
        self.output_input = output_container.findChild(QLineEdit, "input_field")
        self.output_browse_btn = output_container.findChild(QPushButton, "browse_btn")
        self.output_browse_btn.clicked.connect(self.browse_output_dir)
        config_layout.addWidget(output_container)
        
        # 模型设置 - 第一行：模型 + GPU
        model_row1 = QWidget()
        model_layout1 = QHBoxLayout(model_row1)
        model_layout1.setContentsMargins(0, 0, 0, 0)
        model_layout1.setSpacing(16)
        
        # 模型标签
        model_label = QLabel("模型")
        model_label.setStyleSheet("font-size: 13px; color: #6B7280; font-weight: 500;")
        model_label.setFixedWidth(60)
        model_layout1.addWidget(model_label)
        
        # 模型选择
        self.model_combo = self.create_modern_combo(['tiny', 'base', 'small', 'medium', 'large'])
        self.model_combo.setCurrentText(self.config.get('MODEL_SIZE', 'base'))
        self.model_combo.currentTextChanged.connect(self.save_config)
        model_layout1.addWidget(self.model_combo)
        
        model_layout1.addStretch()
        config_layout.addWidget(model_row1)
        
        # 模型设置 - 第二行：语言 + 格式
        model_row2 = QWidget()
        model_layout2 = QHBoxLayout(model_row2)
        model_layout2.setContentsMargins(0, 0, 0, 0)
        model_layout2.setSpacing(16)
        
        # 语言标签
        lang_label = QLabel("语言")
        lang_label.setStyleSheet("font-size: 13px; color: #6B7280; font-weight: 500;")
        lang_label.setFixedWidth(60)
        model_layout2.addWidget(lang_label)
        
        # 语言选择
        self.lang_combo = self.create_modern_combo(['自动', '中文', '英文', '日文'])
        self.lang_combo.setCurrentText(self.config.get('LANGUAGE', '自动'))
        self.lang_combo.currentTextChanged.connect(self.save_config)
        model_layout2.addWidget(self.lang_combo)
        
        # 格式标签
        format_label = QLabel("格式")
        format_label.setStyleSheet("font-size: 13px; color: #6B7280; font-weight: 500;")
        model_layout2.addWidget(format_label)
        
        # 格式选择
        self.format_combo = self.create_modern_combo(['txt', 'srt', 'both'])
        self.format_combo.setCurrentText(self.config.get('OUTPUT_FORMAT', 'txt'))
        self.format_combo.currentTextChanged.connect(self.save_config)
        model_layout2.addWidget(self.format_combo)
        
        model_layout2.addStretch()
        config_layout.addWidget(model_row2)
        
        parent_layout.addWidget(config_widget)
    
    def create_input_row(self, label_text, placeholder, has_browse=False):
        """创建输入行"""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        
        # 标签
        label = QLabel(label_text)
        label.setStyleSheet("font-size: 13px; color: #6B7280; font-weight: 500;")
        label.setFixedWidth(60)
        layout.addWidget(label)
        
        # 输入框
        input_field = QLineEdit()
        input_field.setObjectName("input_field")
        input_field.setPlaceholderText(placeholder)
        input_field.setFixedHeight(40)
        input_field.setStyleSheet("""
            QLineEdit {
                background-color: #F3F4F6;
                border: none;
                border-radius: 8px;
                padding: 0 16px;
                font-size: 14px;
                color: #111827;
            }
            QLineEdit:focus {
                background-color: #E5E7EB;
            }
        """)
        layout.addWidget(input_field)
        
        # 浏览按钮
        if has_browse:
            browse_btn = QPushButton("浏览")
            browse_btn.setObjectName("browse_btn")
            browse_btn.setFixedSize(64, 40)
            browse_btn.setStyleSheet("""
                QPushButton {
                    background-color: #F3F4F6;
                    color: #374151;
                    border: none;
                    border-radius: 8px;
                    font-size: 13px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: #E5E7EB;
                }
            """)
            layout.addWidget(browse_btn)
        
        return container
    
    def create_modern_combo(self, items):
        """创建现代化下拉框"""
        combo = QComboBox()
        combo.addItems(items)
        combo.setFixedHeight(40)
        combo.setStyleSheet("""
            QComboBox {
                background-color: #F3F4F6;
                border: none;
                border-radius: 8px;
                padding: 0 16px;
                font-size: 14px;
                color: #111827;
                min-width: 100px;
            }
            QComboBox:hover {
                background-color: #E5E7EB;
            }
            QComboBox::drop-down {
                border: none;
                width: 24px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #6B7280;
                margin-right: 8px;
            }
        """)
        return combo
    
    def create_progress_section(self, parent_layout):
        """创建进度显示区"""
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: #F3F4F6;
                border: none;
                border-radius: 4px;
            }
            QProgressBar::chunk {
                background-color: #6366F1;
                border-radius: 4px;
            }
        """)
        parent_layout.addWidget(self.progress_bar)
        
        # 状态文字
        self.progress_label = QLabel("就绪")
        self.progress_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                color: #6B7280;
                font-family: 'SF Mono', 'Consolas', monospace;
                margin-top: 8px;
            }
        """)
        parent_layout.addWidget(self.progress_label)
    
    def create_right_panel(self):
        """创建右侧面板"""
        panel = QWidget()
        panel.setStyleSheet("background-color: #FAFAFA;")
        
        layout = QVBoxLayout(panel)
        layout.setSpacing(24)
        layout.setContentsMargins(32, 32, 32, 32)
        
        # 1. 依赖管理（列表形式）
        self.create_dependencies_section(layout)
        
        # 2. 运行日志（终端风格）
        self.create_log_section(layout)
        
        return panel
    
    def create_system_info_section(self, parent_layout):
        """创建系统信息区"""
        # 标题
        title = QLabel("系统信息")
        title.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: 600;
                color: #111827;
            }
        """)
        parent_layout.addWidget(title)
        
        # Tag容器
        tag_container = QWidget()
        tag_layout = QHBoxLayout(tag_container)
        tag_layout.setContentsMargins(0, 0, 0, 0)
        tag_layout.setSpacing(8)
        
        # 系统Tag
        self.os_tag = QLabel()
        self.os_tag.setStyleSheet("""
            QLabel {
                background-color: #F3F4F6;
                color: #374151;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
                font-weight: 500;
            }
        """)
        tag_layout.addWidget(self.os_tag)
        
        # GPU Tag
        self.gpu_tag = QLabel()
        self.gpu_tag.setStyleSheet("""
            QLabel {
                background-color: #DBEAFE;
                color: #1E40AF;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
                font-weight: 500;
            }
        """)
        tag_layout.addWidget(self.gpu_tag)
        
        # CUDA Tag
        self.cuda_tag = QLabel()
        self.cuda_tag.setStyleSheet("""
            QLabel {
                background-color: #D1FAE5;
                color: #065F46;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
                font-weight: 500;
            }
        """)
        tag_layout.addWidget(self.cuda_tag)
        
        tag_layout.addStretch()
        parent_layout.addWidget(tag_container)
    
    def create_dependencies_section(self, parent_layout):
        """创建依赖管理区"""
        # 标题
        title = QLabel("依赖管理")
        title.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: 600;
                color: #111827;
            }
        """)
        parent_layout.addWidget(title)
        
        # 依赖列表容器
        deps_container = QWidget()
        self.deps_layout = QVBoxLayout(deps_container)
        self.deps_layout.setSpacing(8)
        self.deps_layout.setContentsMargins(0, 0, 0, 0)
        
        parent_layout.addWidget(deps_container)
    
    def create_log_section(self, parent_layout):
        """创建日志区"""
        # 标题
        title = QLabel("运行日志")
        title.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: 600;
                color: #111827;
            }
        """)
        parent_layout.addWidget(title)
        
        # 日志文本（终端风格）
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #1E1E1E;
                color: #D4D4D4;
                border: none;
                border-radius: 12px;
                padding: 16px;
                font-family: 'SF Mono', 'Consolas', 'Monaco', monospace;
                font-size: 13px;
                line-height: 1.5;
            }
        """)
        parent_layout.addWidget(self.log_text)
    
    def display_system_info(self):
        """显示系统信息"""
        # 系统Tag
        self.os_tag.setText(f"{platform.system()} {platform.release()}")
        
        # GPU和CUDA信息
        gpu_name = "未检测到"
        cuda_version = "N/A"
        
        try:
            result = subprocess.run(
                ['nvidia-smi', '--query-gpu=name', '--format=csv,noheader'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                gpu_name = result.stdout.strip()
                
                cuda_result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
                if cuda_result.returncode == 0:
                    for line in cuda_result.stdout.split('\n'):
                        if 'CUDA Version' in line:
                            cuda_version = line.split('CUDA Version:')[1].split('|')[0].strip()
                            break
        except Exception:
            pass
        
        self.gpu_tag.setText(f"GPU: {gpu_name}")
        self.cuda_tag.setText(f"CUDA {cuda_version}")
        
        # 依赖状态
        self.update_dependencies()
    
    def update_dependencies(self):
        """更新依赖状态"""
        # 清空现有依赖项
        while self.deps_layout.count():
            item = self.deps_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # ffmpeg（必需）
        ffmpeg_installed = self.ffmpeg_manager.is_installed()
        if ffmpeg_installed:
            ffmpeg_item = DependencyItem("ffmpeg", installed=True)
        else:
            ffmpeg_item = DependencyItem("ffmpeg", installed=False, critical=True)
            if ffmpeg_item.install_btn:
                ffmpeg_item.install_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #DC2626;
                        color: white;
                        border: none;
                        border-radius: 6px;
                        padding: 0 16px;
                        font-size: 13px;
                        font-weight: 500;
                    }
                    QPushButton:hover {
                        background-color: #B91C1C;
                    }
                """)
                ffmpeg_item.install_btn.clicked.connect(self.install_ffmpeg)
        self.deps_layout.addWidget(ffmpeg_item)
        
        # faster-whisper（必需）
        try:
            import faster_whisper
            whisper_item = DependencyItem("faster-whisper", installed=True)
        except ImportError:
            whisper_item = DependencyItem("faster-whisper", installed=False, critical=True)
            if whisper_item.install_btn:
                whisper_item.install_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #DC2626;
                        color: white;
                        border: none;
                        border-radius: 6px;
                        padding: 0 16px;
                        font-size: 13px;
                        font-weight: 500;
                    }
                    QPushButton:hover {
                        background-color: #B91C1C;
                    }
                """)
                whisper_item.install_btn.clicked.connect(self.install_faster_whisper)
        self.deps_layout.addWidget(whisper_item)
        
        # PyTorch（CPU版本）
        try:
            import torch
            torch_item = DependencyItem(f"PyTorch {torch.__version__}", installed=True)
        except ImportError:
            torch_item = DependencyItem("PyTorch", installed=False, critical=True)
            if torch_item.install_btn:
                torch_item.install_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #DC2626;
                        color: white;
                        border: none;
                        border-radius: 6px;
                        padding: 0 16px;
                        font-size: 13px;
                        font-weight: 500;
                    }
                    QPushButton:hover {
                        background-color: #B91C1C;
                    }
                """)
                torch_item.install_btn.clicked.connect(self.install_pytorch)
        self.deps_layout.addWidget(torch_item)
    
    def install_pytorch(self):
        """安装PyTorch CPU版本"""
        reply = QMessageBox.question(
            self, "确认安装",
            "安装 PyTorch?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            self.append_log("安装PyTorch CPU版本...")
            self.run_install_command(
                "PyTorch",
                ["pip", "install", "torch", "torchvision", "torchaudio"]
            )
    
    def install_faster_whisper(self):
        """安装faster-whisper"""
        reply = QMessageBox.question(
            self, "确认安装",
            "安装 faster-whisper?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            self.run_install_command(
                "faster-whisper",
                ["pip", "install", "faster-whisper"]
            )
    
    def install_ffmpeg(self):
        """安装ffmpeg（自动下载或手动安装）"""
        # 询问用户选择安装方式
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Question)
        msg.setWindowTitle("安装 ffmpeg")
        msg.setText("请选择 ffmpeg 安装方式")
        msg.setInformativeText(
            "自动下载：程序将自动下载并安装 ffmpeg 到用户目录\n"
            "手动安装：查看手动安装指引"
        )
        
        # 添加按钮
        auto_btn = QPushButton("自动下载")
        manual_btn = QPushButton("手动安装")
        cancel_btn = QPushButton("取消")
        
        msg.addButton(auto_btn, QMessageBox.AcceptRole)
        msg.addButton(manual_btn, QMessageBox.ActionRole)
        msg.addButton(cancel_btn, QMessageBox.RejectRole)
        
        msg.setStyleSheet("""
            QMessageBox {
                font-size: 13px;
            }
            QPushButton {
                background-color: #3B82F6;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 13px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #2563EB;
            }
        """)
        
        result = msg.exec()
        clicked_button = msg.clickedButton()
        
        if clicked_button == auto_btn:
            # 自动下载
            self.start_ffmpeg_download()
        elif clicked_button == manual_btn:
            # 手动安装
            self.show_manual_install_guide()
    
    def start_ffmpeg_download(self):
        """开始自动下载 ffmpeg"""
        self.append_log("开始下载 ffmpeg...")
        self.start_btn.setEnabled(False)
        
        self.ffmpeg_download_thread = FFmpegDownloadWorker()
        self.ffmpeg_download_thread.progress_signal.connect(self.append_log)
        self.ffmpeg_download_thread.finished_signal.connect(self.on_ffmpeg_download_finished)
        self.ffmpeg_download_thread.start()
    
    def on_ffmpeg_download_finished(self, success: bool, message: str):
        """ffmpeg 下载完成"""
        self.start_btn.setEnabled(True)
        
        if success:
            self.append_log(f"✅ {message}")
            QMessageBox.information(self, "成功", f"{message}\n\nffmpeg 已安装到用户目录")
            # 更新依赖状态
            self.update_dependencies()
        else:
            self.append_log(f"❌ {message}")
            QMessageBox.warning(self, "失败", message)
    
    def show_manual_install_guide(self):
        """显示手动安装指引"""
        from PySide6.QtWidgets import QApplication
        
        # 创建自定义对话框
        dialog = QMessageBox(self)
        dialog.setIcon(QMessageBox.Information)
        dialog.setWindowTitle("手动安装 ffmpeg")
        dialog.setText("ffmpeg 是系统级工具，需要手动安装")
        
        # 根据操作系统提供不同的安装指引
        system = platform.system()
        
        if system == "Windows":
            install_guide = (
                "Windows 安装方法：\n\n"
                "方法1 - 使用包管理器（推荐）：\n"
                "  choco install ffmpeg\n\n"
                "方法2 - 手动安装：\n"
                "  1. 下载: https://www.gyan.dev/ffmpeg/builds/\n"
                "  2. 选择 'ffmpeg-release-essentials.zip'\n"
                "  3. 解压并将 bin 目录添加到 PATH"
            )
            download_url = "https://www.gyan.dev/ffmpeg/builds/"
            choco_cmd = "choco install ffmpeg"
        elif system == "Darwin":
            install_guide = (
                "macOS 安装方法：\n\n"
                "方法1 - 使用 Homebrew（推荐）：\n"
                "  brew install ffmpeg\n\n"
                "方法2 - 使用 MacPorts：\n"
                "  sudo port install ffmpeg"
            )
            download_url = "https://ffmpeg.org/download.html"
            choco_cmd = "brew install ffmpeg"
        else:  # Linux
            install_guide = (
                "Linux 安装方法：\n\n"
                "Ubuntu/Debian：\n"
                "  sudo apt update && sudo apt install ffmpeg\n\n"
                "CentOS/RHEL：\n"
                "  sudo yum install ffmpeg"
            )
            download_url = "https://ffmpeg.org/download.html"
            choco_cmd = "sudo apt install ffmpeg"
        
        dialog.setInformativeText(install_guide)
        
        # 添加自定义按钮
        copy_url_btn = QPushButton("复制下载链接")
        copy_cmd_btn = QPushButton("复制安装命令")
        ok_btn = QPushButton("确定")
        
        dialog.addButton(copy_url_btn, QMessageBox.ActionRole)
        dialog.addButton(copy_cmd_btn, QMessageBox.ActionRole)
        dialog.addButton(ok_btn, QMessageBox.AcceptRole)
        
        dialog.setStyleSheet("""
            QMessageBox {
                font-size: 13px;
            }
            QMessageBox QLabel {
                min-width: 500px;
            }
            QPushButton {
                background-color: #3B82F6;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 13px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #2563EB;
            }
        """)
        
        # 连接按钮事件
        def copy_url():
            clipboard = QApplication.clipboard()
            clipboard.setText(download_url)
            self.append_log(f"✅ 已复制下载链接: {download_url}")
        
        def copy_cmd():
            clipboard = QApplication.clipboard()
            clipboard.setText(choco_cmd)
            self.append_log(f"✅ 已复制安装命令: {choco_cmd}")
        
        copy_url_btn.clicked.connect(copy_url)
        copy_cmd_btn.clicked.connect(copy_cmd)
        
        dialog.exec()
    
    def run_install_command(self, title: str, command: list):
        """执行安装命令"""
        self.start_btn.setEnabled(False)
        
        self.install_thread = InstallWorker(title, command)
        self.install_thread.progress_signal.connect(self.append_log)
        self.install_thread.finished_signal.connect(self.on_install_finished)
        self.install_thread.start()
    
    def on_install_finished(self, success: bool, message: str):
        """安装完成"""
        self.start_btn.setEnabled(True)
        
        if success:
            self.append_log(f"✅ {message}")
            
            # 检查是否是PyTorch安装
            if "PyTorch" in message:
                # 提示用户并自动重启
                QMessageBox.information(
                    self, "安装成功",
                    f"{message}\n\n"
                    "⚠️ PyTorch版本已更改，程序将自动重启以加载新版本。",
                    QMessageBox.Ok
                )
                
                # 自动重启程序
                import sys
                import os
                python = sys.executable
                os.execl(python, python, *sys.argv)
            else:
                QMessageBox.information(self, "成功", message)
                self.update_dependencies()
        else:
            self.append_log(f"❌ {message}")
            QMessageBox.warning(self, "失败", message)
            self.update_dependencies()
    
    def on_mode_changed(self):
        """模式改变"""
        if self.single_radio.isChecked():
            self.file_input.setPlaceholderText("选择文件...")
        else:
            self.file_input.setPlaceholderText("选择目录...")
    
    def browse_file(self):
        """浏览文件"""
        if self.single_radio.isChecked():
            file_path, _ = QFileDialog.getOpenFileName(
                self, "选择文件", "",
                "媒体文件 (*.mp4 *.mkv *.mov *.avi *.flv *.wmv *.mp3 *.wav *.m4a *.flac *.aac *.ogg);;所有文件 (*.*)"
            )
            if file_path:
                self.file_input.setText(file_path)
        else:
            dir_path = QFileDialog.getExistingDirectory(self, "选择目录")
            if dir_path:
                self.file_input.setText(dir_path)
    
    def browse_output_dir(self):
        """浏览输出目录"""
        dir_path = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if dir_path:
            self.output_input.setText(dir_path)
    
    def start_transcription(self):
        """开始转写"""
        input_path = self.file_input.text().strip()
        if not input_path:
            QMessageBox.warning(self, "警告", "请选择输入路径")
            return
        
        if not os.path.exists(input_path):
            QMessageBox.warning(self, "警告", f"路径不存在: {input_path}")
            return
        
        output_dir = self.output_input.text().strip() or None
        model_size = self.model_combo.currentText()
        
        lang_text = self.lang_combo.currentText()
        language = None if lang_text == '自动' else {'中文': 'zh', '英文': 'en', '日文': 'ja'}.get(lang_text)
        
        format_text = self.format_combo.currentText()
        output_format = 'both' if format_text == 'both' else format_text
        
        if not TranscriptionService.check_ffmpeg():
            QMessageBox.warning(self, "警告", "ffmpeg未安装")
            return
        
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        self.append_log(f"\n{'─' * 50}")
        self.append_log(f"🚀 开始转写: {input_path}")
        self.append_log(f"   模型: {model_size} | 语言: {lang_text}")
        self.append_log(f"{'─' * 50}\n")
        
        is_batch = self.batch_radio.isChecked()
        self.worker_thread = TranscriptionWorker(
            self.service, input_path, output_dir, model_size,
            False, language, output_format, is_batch  # use_gpu=False，始终使用CPU
        )
        self.worker_thread.progress_signal.connect(self.update_progress)
        self.worker_thread.file_progress_signal.connect(lambda msg: self.append_log(f"   {msg}"))
        self.worker_thread.finished_signal.connect(self.on_transcription_finished)
        self.worker_thread.start()
    
    def stop_transcription(self):
        """停止转写"""
        if self.worker_thread and self.worker_thread.isRunning():
            self.worker_thread.terminate()
            self.append_log("\n⚠️  用户取消操作\n")
            self.on_transcription_finished(False, "用户取消", [])
    
    def update_progress(self, msg: str):
        """更新进度"""
        self.progress_label.setText(msg)
        self.append_log(msg)
        
        if "处理文件" in msg and "/" in msg:
            try:
                parts = msg.split("处理文件")[1].split(":")[0].strip()
                current, total = parts.split("/")
                progress = int(current) / int(total) * 100
                self.progress_bar.setValue(int(progress))
            except Exception:
                pass
    
    def on_transcription_finished(self, success: bool, msg: str, output_files: list):
        """转写完成"""
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
        if success:
            self.progress_bar.setValue(100)
            self.append_log(f"\n✅ {msg}")
            if output_files:
                self.append_log("\n📄 输出文件:")
                for file_path in output_files:
                    self.append_log(f"   • {file_path}")
            
            QMessageBox.information(self, "完成", f"{msg}\n\n输出: {len(output_files)} 个文件")
        else:
            self.append_log(f"\n❌ {msg}")
            QMessageBox.warning(self, "失败", msg)
    
    def clear_all(self):
        """清空"""
        self.file_input.clear()
        self.output_input.clear()
        self.progress_bar.setValue(0)
        self.progress_label.setText("就绪")
        self.log_text.clear()
    
    def append_log(self, msg: str):
        """添加日志"""
        self.log_text.append(msg)
