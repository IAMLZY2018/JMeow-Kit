# -*- coding: utf-8 -*-
"""
短视频工具页面模块 - 多平台视频解析下载
"""
import asyncio
import re
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QMessageBox, QFileDialog,
    QProgressBar, QScrollArea
)
from PySide6.QtCore import QThread, Signal, QSize, Qt
from PySide6.QtGui import QFont, QPixmap, QImage

# 导入视频解析器
from video.parser import (
    parse_video_share_url,
    parse_video_id,
    VideoSource,
    VideoInfo
)


class VideoParserThread(QThread):
    """视频解析工作线程"""
    log_signal = Signal(str)
    result_signal = Signal(object)
    error_signal = Signal(str)
    
    def __init__(self, url):
        super().__init__()
        self.url = url
    
    def run(self):
        try:
            url_reg = re.compile(r"http[s]?://[\w.-]+[\w/-]*[\w.-]*\??[\w=&:\-\+%]*[/]*")
            match = url_reg.search(self.url)
            if not match:
                self.error_signal.emit("无效的URL格式")
                return
            
            video_url = match.group()
            self.log_signal.emit(f"正在解析: {video_url}")
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                video_info = loop.run_until_complete(parse_video_share_url(video_url))
                self.result_signal.emit(video_info)
            finally:
                loop.close()
                
        except Exception as e:
            self.error_signal.emit(f"解析失败: {str(e)}")


class VideoDownloadThread(QThread):
    """视频下载工作线程"""
    progress_signal = Signal(int)
    finished_signal = Signal(str)
    error_signal = Signal(str)
    
    def __init__(self, url, save_path):
        super().__init__()
        self.url = url
        self.save_path = save_path
    
    def run(self):
        try:
            import httpx
            with httpx.stream("GET", self.url, follow_redirects=True, timeout=60) as response:
                total = int(response.headers.get("content-length", 0))
                downloaded = 0
                with open(self.save_path, "wb") as f:
                    for chunk in response.iter_bytes(chunk_size=8192):
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total > 0:
                            progress = int(downloaded / total * 100)
                            self.progress_signal.emit(progress)
            
            self.finished_signal.emit(self.save_path)
        except Exception as e:
            self.error_signal.emit(f"下载失败: {str(e)}")


class ShortVideoToolPage(QWidget):
    """短视频工具页面"""
    
    def __init__(self):
        super().__init__()
        self.parser_thread = None
        self.download_thread = None
        self.current_video_info = None
        self.init_ui()
    
    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 输入区域
        input_group = QGroupBox("视频解析")
        input_layout = QVBoxLayout(input_group)
        input_layout.setSpacing(10)
        
        # 平台提示
        platform_layout = QHBoxLayout()
        platform_layout.addWidget(QLabel("支持平台:"))
        platform_label = QLabel("抖音 | 快手 | B站 | 小红书 | 微博 | 西瓜视频 | 微视 | 皮皮虾 | 虎牙 | AcFun | 好看视频 | Twitter等")
        platform_label.setStyleSheet("color: #666;")
        platform_layout.addWidget(platform_label)
        platform_layout.addStretch()
        input_layout.addLayout(platform_layout)
        
        # URL输入
        url_layout = QHBoxLayout()
        url_layout.addWidget(QLabel("分享链接:"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("粘贴视频分享链接...")
        url_layout.addWidget(self.url_input)
        input_layout.addLayout(url_layout)
        
        # 按钮行
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.parse_btn = QPushButton("解析视频")
        self.parse_btn.clicked.connect(self.start_parse)
        btn_layout.addWidget(self.parse_btn)
        
        self.clear_btn = QPushButton("清空")
        self.clear_btn.clicked.connect(self.clear_all)
        btn_layout.addWidget(self.clear_btn)
        
        btn_layout.addStretch()
        input_layout.addLayout(btn_layout)
        
        main_layout.addWidget(input_group)
        
        # 解析结果区域
        result_group = QGroupBox("解析结果")
        result_layout = QVBoxLayout(result_group)
        
        # 结果内容区域（左侧信息，右侧封面）
        result_content_layout = QHBoxLayout()
        
        # 左侧：文字信息
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setMinimumHeight(120)
        self.result_text.setPlaceholderText("解析结果将显示在这里...")
        result_content_layout.addWidget(self.result_text, 1)
        
        # 右侧：封面图片
        cover_layout = QVBoxLayout()
        cover_title = QLabel("封面预览")
        cover_title.setAlignment(Qt.AlignCenter)
        cover_layout.addWidget(cover_title)
        
        self.cover_label = QLabel()
        self.cover_label.setFixedSize(160, 160)
        self.cover_label.setAlignment(Qt.AlignCenter)
        self.cover_label.setStyleSheet("background-color: #f0f0f0; border: 1px solid #ddd;")
        self.cover_label.setText("暂无封面")
        cover_layout.addWidget(self.cover_label)
        cover_layout.addStretch()
        
        result_content_layout.addLayout(cover_layout)
        result_layout.addLayout(result_content_layout)
        
        # 结果操作按钮
        result_btn_layout = QHBoxLayout()
        result_btn_layout.setSpacing(10)
        
        self.download_btn = QPushButton("下载视频")
        self.download_btn.clicked.connect(self.download_current_video)
        self.download_btn.setEnabled(False)
        result_btn_layout.addWidget(self.download_btn)
        
        self.copy_url_btn = QPushButton("复制视频链接")
        self.copy_url_btn.clicked.connect(self.copy_video_url)
        self.copy_url_btn.setEnabled(False)
        result_btn_layout.addWidget(self.copy_url_btn)
        
        self.copy_cover_btn = QPushButton("复制封面链接")
        self.copy_cover_btn.clicked.connect(self.copy_cover_url)
        self.copy_cover_btn.setEnabled(False)
        result_btn_layout.addWidget(self.copy_cover_btn)
        
        self.download_images_btn = QPushButton("下载图集")
        self.download_images_btn.clicked.connect(self.download_current_images)
        self.download_images_btn.setEnabled(False)
        result_btn_layout.addWidget(self.download_images_btn)
        
        result_btn_layout.addStretch()
        result_layout.addLayout(result_btn_layout)
        
        main_layout.addWidget(result_group)
        
        # 进度显示
        progress_group = QGroupBox("下载进度")
        progress_layout = QVBoxLayout(progress_group)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p%")
        progress_layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("等待操作...")
        progress_layout.addWidget(self.progress_label)
        
        main_layout.addWidget(progress_group)
        
        # 日志区域
        log_group = QGroupBox("运行日志")
        log_layout = QVBoxLayout(log_group)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(150)
        log_layout.addWidget(self.log_text)
        
        main_layout.addWidget(log_group)
        
        # 添加弹性空间
        main_layout.addStretch()
    
    def start_parse(self):
        """开始解析"""
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "警告", "请输入视频分享链接")
            return
        
        self.parse_btn.setEnabled(False)
        self.append_log("开始解析视频...")
        
        # 创建解析线程
        thread = VideoParserThread(url)
        thread.log_signal.connect(self.append_log)
        thread.result_signal.connect(self.show_result)
        thread.error_signal.connect(self.parse_error)
        thread.start()
        self.parser_thread = thread
    
    def show_result(self, video_info: VideoInfo):
        """显示解析结果"""
        self.current_video_info = video_info
        self.parse_btn.setEnabled(True)
        
        # 构建结果文本
        result_lines = []
        
        if video_info.title:
            result_lines.append(f"标题: {video_info.title}")
        
        if video_info.author.name:
            result_lines.append(f"作者: {video_info.author.name}")
        
        if video_info.video_url:
            url_display = video_info.video_url[:60] + "..." if len(video_info.video_url) > 60 else video_info.video_url
            result_lines.append(f"视频地址: {url_display}")
            self.download_btn.setEnabled(True)
            self.copy_url_btn.setEnabled(True)
        else:
            self.download_btn.setEnabled(False)
            self.copy_url_btn.setEnabled(False)
        
        if video_info.cover_url:
            self.copy_cover_btn.setEnabled(True)
            # 加载封面图片
            self.load_cover_image(video_info.cover_url)
        
        if video_info.images:
            result_lines.append(f"图集: 共 {len(video_info.images)} 张图片")
            self.download_images_btn.setEnabled(True)
        else:
            self.download_images_btn.setEnabled(False)
        
        self.result_text.setText("\n".join(result_lines))
        self.append_log("✅ 解析完成")
    
    def load_cover_image(self, cover_url):
        """加载封面图片"""
        import httpx
        try:
            response = httpx.get(cover_url, follow_redirects=True, timeout=10)
            if response.status_code == 200:
                image = QImage()
                image.loadFromData(response.content)
                if not image.isNull():
                    # 缩放图片以适应标签大小，保持比例
                    pixmap = QPixmap.fromImage(image)
                    scaled_pixmap = pixmap.scaled(
                        self.cover_label.size(),
                        Qt.KeepAspectRatio,
                        Qt.SmoothTransformation
                    )
                    self.cover_label.setPixmap(scaled_pixmap)
                    self.append_log("✅ 封面加载成功")
                else:
                    self.cover_label.setText("加载失败")
            else:
                self.cover_label.setText("加载失败")
        except Exception as e:
            self.cover_label.setText("加载失败")
            self.append_log(f"封面加载失败: {e}")
    
    def parse_error(self, error_msg):
        """解析错误"""
        self.parse_btn.setEnabled(True)
        self.append_log(f"❌ {error_msg}")
        QMessageBox.warning(self, "解析失败", error_msg)
    
    def download_current_video(self):
        """下载当前视频"""
        if not self.current_video_info or not self.current_video_info.video_url:
            return
        
        video_url = self.current_video_info.video_url
        title = self.current_video_info.title
        
        default_name = f"{title[:30] if title else 'video'}.mp4"
        default_name = re.sub(r'[<>:"/\\|?*]', '', default_name)
        
        save_path, _ = QFileDialog.getSaveFileName(
            self, "保存视频", default_name, "视频文件 (*.mp4)"
        )
        
        if save_path:
            self.append_log("开始下载视频...")
            thread = VideoDownloadThread(video_url, save_path)
            thread.progress_signal.connect(self.update_progress)
            thread.finished_signal.connect(self.download_finished)
            thread.error_signal.connect(self.download_error)
            thread.start()
            self.download_thread = thread
    
    def download_current_images(self):
        """下载当前图集"""
        if not self.current_video_info or not self.current_video_info.images:
            return
        
        images = self.current_video_info.images
        title = self.current_video_info.title
        
        folder_name = f"{title[:20] if title else 'images'}"
        folder_name = re.sub(r'[<>:"/\\|?*]', '', folder_name)
        
        save_dir = QFileDialog.getExistingDirectory(self, "选择保存目录")
        if save_dir:
            save_dir = Path(save_dir) / folder_name
            save_dir.mkdir(exist_ok=True)
            
            self.append_log(f"开始下载图集，共 {len(images)} 张...")
            
            import threading
            thread = threading.Thread(target=lambda: self._download_images_async(images, save_dir))
            thread.start()
    
    def _download_images_async(self, images, save_dir):
        """异步下载图片"""
        import httpx
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        async def download_all():
            async with httpx.AsyncClient(timeout=30) as client:
                for i, img in enumerate(images):
                    try:
                        response = await client.get(img.url, follow_redirects=True)
                        img_path = save_dir / f"{i+1:03d}.jpg"
                        with open(img_path, "wb") as f:
                            f.write(response.content)
                        self.append_log(f"✅ 下载图片 {i+1}/{len(images)}")
                    except Exception as e:
                        self.append_log(f"❌ 图片 {i+1} 下载失败: {e}")
            
            self.append_log(f"✅ 图集下载完成，保存至: {save_dir}")
        
        try:
            loop.run_until_complete(download_all())
        finally:
            loop.close()
    
    def copy_video_url(self):
        """复制视频链接"""
        if self.current_video_info and self.current_video_info.video_url:
            self.copy_to_clipboard(self.current_video_info.video_url)
    
    def copy_cover_url(self):
        """复制封面链接"""
        if self.current_video_info and self.current_video_info.cover_url:
            self.copy_to_clipboard(self.current_video_info.cover_url)
    
    def download_finished(self, path):
        """下载完成"""
        self.progress_bar.setValue(100)
        self.progress_label.setText("下载完成")
        self.append_log(f"✅ 视频已保存: {path}")
        QMessageBox.information(self, "下载完成", f"视频已保存到:\n{path}")
    
    def download_error(self, error_msg):
        """下载错误"""
        self.append_log(f"❌ {error_msg}")
        QMessageBox.warning(self, "下载失败", error_msg)
    
    def update_progress(self, value):
        """更新进度"""
        self.progress_bar.setValue(value)
        self.progress_label.setText(f"下载中: {value}%")
    
    def copy_to_clipboard(self, text):
        """复制到剪贴板"""
        from PySide6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        self.append_log("✅ 已复制到剪贴板")
        QMessageBox.information(self, "提示", "链接已复制到剪贴板")
    
    def clear_all(self):
        """清空所有"""
        self.url_input.clear()
        self.result_text.clear()
        self.cover_label.clear()
        self.cover_label.setText("暂无封面")
        self.progress_bar.setValue(0)
        self.progress_label.setText("等待操作...")
        self.current_video_info = None
        self.download_btn.setEnabled(False)
        self.copy_url_btn.setEnabled(False)
        self.copy_cover_btn.setEnabled(False)
        self.download_images_btn.setEnabled(False)
        self.log_text.clear()
    
    def append_log(self, msg):
        """添加日志"""
        self.log_text.append(msg)
