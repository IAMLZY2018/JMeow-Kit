# -*- coding: utf-8 -*-
"""
设置对话框模块
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSpinBox, QDoubleSpinBox, QComboBox, QGroupBox, QMessageBox
)


class SettingsDialog(QDialog):
    """设置对话框"""
    
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("采集参数设置")
        self.setMinimumSize(450, 400)
        self.setModal(True)  # 模态对话框
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # 参数设置区域
        params_group = QGroupBox("参数设置")
        params_layout = QVBoxLayout(params_group)
        params_layout.setSpacing(10)
        
        # SCROLL_STEPS
        steps_layout = QHBoxLayout()
        steps_layout.addWidget(QLabel("每轮滚动步数:"))
        self.scroll_steps_spin = QSpinBox()
        self.scroll_steps_spin.setRange(1, 10)
        self.scroll_steps_spin.setValue(self.config.get("SCROLL_STEPS"))
        steps_layout.addWidget(self.scroll_steps_spin)
        steps_layout.addStretch()
        params_layout.addLayout(steps_layout)
        
        # SCROLL_DELTA
        delta_layout = QHBoxLayout()
        delta_layout.addWidget(QLabel("每步滚动基准幅度(px):"))
        self.scroll_delta_spin = QSpinBox()
        self.scroll_delta_spin.setRange(100, 2000)
        self.scroll_delta_spin.setValue(self.config.get("SCROLL_DELTA"))
        delta_layout.addWidget(self.scroll_delta_spin)
        delta_layout.addStretch()
        params_layout.addLayout(delta_layout)
        
        # SCROLL_JITTER
        jitter_layout = QHBoxLayout()
        jitter_layout.addWidget(QLabel("每步幅度随机浮动范围(px):"))
        self.scroll_jitter_spin = QSpinBox()
        self.scroll_jitter_spin.setRange(0, 500)
        self.scroll_jitter_spin.setValue(self.config.get("SCROLL_JITTER"))
        jitter_layout.addWidget(self.scroll_jitter_spin)
        jitter_layout.addStretch()
        params_layout.addLayout(jitter_layout)
        
        # SCROLL_PAUSE
        pause_layout = QHBoxLayout()
        pause_layout.addWidget(QLabel("每步滚动间隔(秒):"))
        self.scroll_pause_spin = QDoubleSpinBox()
        self.scroll_pause_spin.setRange(0.1, 5.0)
        self.scroll_pause_spin.setSingleStep(0.1)
        self.scroll_pause_spin.setValue(self.config.get("SCROLL_PAUSE"))
        pause_layout.addWidget(self.scroll_pause_spin)
        pause_layout.addStretch()
        params_layout.addLayout(pause_layout)
        
        # NO_GROWTH_LIMIT
        limit_layout = QHBoxLayout()
        limit_layout.addWidget(QLabel("连续无新增多少轮才结束:"))
        self.no_growth_spin = QSpinBox()
        self.no_growth_spin.setRange(1, 20)
        self.no_growth_spin.setValue(self.config.get("NO_GROWTH_LIMIT"))
        limit_layout.addWidget(self.no_growth_spin)
        limit_layout.addStretch()
        params_layout.addLayout(limit_layout)
        
        # COLLECT_MODE
        mode_layout = QHBoxLayout()
        mode_layout.addWidget(QLabel("采集模式:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["fast - 极速模式(XHR拦截)", "stable - 稳定模式(DOM解析)"])
        current_mode = self.config.get("COLLECT_MODE", "fast")
        self.mode_combo.setCurrentIndex(0 if current_mode == "fast" else 1)
        mode_layout.addWidget(self.mode_combo)
        mode_layout.addStretch()
        params_layout.addLayout(mode_layout)
        
        layout.addWidget(params_group)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def save_settings(self):
        """保存设置"""
        self.config.set("SCROLL_STEPS", self.scroll_steps_spin.value())
        self.config.set("SCROLL_DELTA", self.scroll_delta_spin.value())
        self.config.set("SCROLL_JITTER", self.scroll_jitter_spin.value())
        self.config.set("SCROLL_PAUSE", self.scroll_pause_spin.value())
        self.config.set("NO_GROWTH_LIMIT", self.no_growth_spin.value())
        
        # 保存采集模式
        mode_text = self.mode_combo.currentText()
        self.config.set("COLLECT_MODE", "fast" if mode_text.startswith("fast") else "stable")
        
        self.config.save_config()
        
        QMessageBox.information(self, "成功", "设置已保存")
        self.accept()  # 关闭对话框并返回 Accepted
