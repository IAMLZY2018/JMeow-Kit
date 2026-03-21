# -*- coding: utf-8 -*-
"""
数字滚动组件 - 电商平台销售额效果
"""
from PySide6.QtWidgets import QLabel, QWidget, QHBoxLayout
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property, QTimer
from PySide6.QtGui import QFont


class RollingNumberWidget(QWidget):
    """数字滚动显示组件（带千分位）"""
    
    def __init__(self, parent=None, prefix="", suffix=""):
        super().__init__(parent)
        self.prefix = prefix
        self.suffix = suffix
        self._current_value = 0
        self._target_value = 0
        
        # 动画相关
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self._animate_step)
        self.step_value = 0
        
        self.init_ui()
    
    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        
        # 前缀
        if self.prefix:
            self.prefix_label = QLabel(self.prefix)
            self.prefix_label.setStyleSheet("""
                QLabel {
                    font-size: 28px;
                    font-weight: bold;
                    color: #1976d2;
                }
            """)
            layout.addWidget(self.prefix_label)
        
        # 数字标签（单个标签显示带千分位的数字）
        self.number_label = QLabel("0")
        self.number_label.setStyleSheet("""
            QLabel {
                font-size: 28px;
                font-weight: bold;
                color: #1976d2;
            }
        """)
        layout.addWidget(self.number_label)
        
        # 后缀
        if self.suffix:
            self.suffix_label = QLabel(self.suffix)
            self.suffix_label.setStyleSheet("""
                QLabel {
                    font-size: 28px;
                    font-weight: bold;
                    color: #1976d2;
                }
            """)
            layout.addWidget(self.suffix_label)
        
        layout.addStretch()
    
    def set_value(self, value):
        """设置目标值，开始滚动动画"""
        self._target_value = value
        self._start_animation()
    
    def _start_animation(self):
        """开始滚动动画"""
        self.step_value = self._current_value
        diff = self._target_value - self._current_value
        
        if diff == 0:
            return
        
        # 根据差值计算步长和间隔
        if abs(diff) > 1000:
            step = max(1, abs(diff) // 50)
            interval = 20
        elif abs(diff) > 100:
            step = max(1, abs(diff) // 30)
            interval = 30
        else:
            step = 1
            interval = 50
        
        self.step_increment = step if diff > 0 else -step
        self.animation_timer.start(interval)
    
    def _animate_step(self):
        """动画步进"""
        remaining = self._target_value - self.step_value
        
        if remaining == 0:
            self.animation_timer.stop()
            self._current_value = self._target_value
            return
        
        # 计算这一步的增量
        if abs(remaining) <= abs(self.step_increment):
            self.step_value = self._target_value
            self.animation_timer.stop()
        else:
            self.step_value += self.step_increment
        
        self._update_display()
    
    def _update_display(self):
        """更新显示"""
        # 格式化数字，添加千分位逗号
        formatted_number = "{:,}".format(abs(self.step_value))
        self.number_label.setText(formatted_number)
        self._current_value = self.step_value
    
    def reset(self):
        """重置为0"""
        self.animation_timer.stop()
        self._current_value = 0
        self._target_value = 0
        self.step_value = 0
        self.number_label.setText("0")


class StatsProgressWidget(QWidget):
    """统计进度显示组件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        # 第一行：已采集数量
        row1 = QHBoxLayout()
        row1.setSpacing(10)
        
        label1 = QLabel("已采集")
        label1.setStyleSheet("font-size: 14px; color: #666;")
        row1.addWidget(label1)
        
        self.count_widget = RollingNumberWidget(self, suffix=" 条")
        row1.addWidget(self.count_widget)
        
        # 添加总数提示标签
        self.total_label = QLabel("")
        self.total_label.setStyleSheet("font-size: 12px; color: #999;")
        row1.addWidget(self.total_label)
        
        row1.addStretch()
        layout.addLayout(row1)
        
        # 第二行：状态信息
        row2 = QHBoxLayout()
        row2.setSpacing(10)
        
        self.status_label = QLabel("等待开始...")
        self.status_label.setStyleSheet("font-size: 13px; color: #999;")
        row2.addWidget(self.status_label)
        
        row2.addStretch()
        layout.addLayout(row2)
    
    def set_count(self, count):
        """设置采集数量"""
        self.count_widget.set_value(count)
    
    def set_total(self, total):
        """设置总数提示"""
        if total > 0:
            self.total_label.setText(f"（当前链接主子评论数：{total}条）")
        else:
            self.total_label.setText("")
    
    def set_status(self, status):
        """设置状态文本"""
        self.status_label.setText(status)
    
    def reset(self):
        """重置"""
        self.count_widget.reset()
        self.total_label.setText("")
        self.status_label.setText("等待开始...")


from PySide6.QtWidgets import QVBoxLayout
