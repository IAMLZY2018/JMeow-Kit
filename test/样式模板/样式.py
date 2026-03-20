"""
PySide6 毛玻璃白色风格组件样例
--------------------------------
覆盖常用控件：窗口、按钮、输入框、下拉框、复选框、
           单选框、滑块、进度条、表格、文本框、分组框、标签页

依赖：
    pip install pyside6

运行：
    python frosted_glass_components.py

实现方式：
    - 纯 QSS 模拟毛玻璃（半透明白 + 细边框 + 白色阴影）
    - 窗口背景用渐变模拟磨砂感
    - 无需调用平台 API，三平台通用
"""

import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QLineEdit, QPushButton, QTextEdit,
    QComboBox, QCheckBox, QRadioButton, QSlider, QProgressBar,
    QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox,
    QTabWidget, QSpinBox, QScrollArea, QFrame,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QPalette, QColor, QLinearGradient, QBrush


# ── 全局 QSS ──────────────────────────────────────────────────────────────

FROSTED_QSS = """

/* ── 全局 ── */
QWidget {
    font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    font-size: 13px;
    color: #1a1a2e;
    background: transparent;
}

/* ── 主窗口背景（模拟磨砂渐变）── */
QMainWindow, QDialog {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:1,
        stop:0   #e8eaf6,
        stop:0.4 #f3e5f5,
        stop:0.7 #e1f5fe,
        stop:1   #f1f8e9
    );
}

/* ── 毛玻璃卡片基础类（用 QFrame 承载）── */
QFrame#card {
    background: rgba(255, 255, 255, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.85);
    border-radius: 16px;
}

/* ── QGroupBox ── */
QGroupBox {
    background: rgba(255, 255, 255, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.75);
    border-radius: 12px;
    margin-top: 20px;
    padding: 12px 10px 10px 10px;
    font-weight: 600;
    color: #3a3a5c;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 14px;
    top: 2px;
    padding: 0 6px;
    background: transparent;
    color: #5c5c8a;
    font-size: 12px;
    letter-spacing: 0.5px;
}

/* ── QLabel ── */
QLabel {
    background: transparent;
    color: #2d2d4e;
}
QLabel#heading {
    font-size: 20px;
    font-weight: 700;
    color: #1a1a2e;
    letter-spacing: -0.3px;
}
QLabel#muted {
    color: #8888aa;
    font-size: 12px;
}

/* ── QPushButton ── */
QPushButton {
    background: rgba(255, 255, 255, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.9);
    border-radius: 10px;
    padding: 8px 20px;
    color: #2d2d4e;
    font-weight: 500;
    min-height: 32px;
}
QPushButton:hover {
    background: rgba(255, 255, 255, 0.85);
    border-color: rgba(150, 120, 255, 0.5);
    color: #1a1a2e;
}
QPushButton:pressed {
    background: rgba(230, 230, 255, 0.75);
    border-color: rgba(120, 90, 220, 0.6);
}
QPushButton:disabled {
    background: rgba(200, 200, 220, 0.3);
    color: #aaaacc;
    border-color: rgba(200, 200, 220, 0.4);
}

/* 主色按钮 */
QPushButton#primary {
    background: rgba(100, 80, 220, 0.75);
    border: 1px solid rgba(130, 110, 255, 0.6);
    color: #ffffff;
    font-weight: 600;
}
QPushButton#primary:hover {
    background: rgba(110, 90, 235, 0.88);
}
QPushButton#primary:pressed {
    background: rgba(80, 60, 200, 0.9);
}

/* 危险按钮 */
QPushButton#danger {
    background: rgba(220, 50, 80, 0.65);
    border: 1px solid rgba(240, 80, 100, 0.5);
    color: #ffffff;
    font-weight: 600;
}
QPushButton#danger:hover {
    background: rgba(235, 60, 90, 0.82);
}

/* 幽灵按钮（只有边框）*/
QPushButton#ghost {
    background: transparent;
    border: 1px solid rgba(100, 80, 220, 0.45);
    color: #6450dc;
}
QPushButton#ghost:hover {
    background: rgba(100, 80, 220, 0.08);
}

/* ── QLineEdit ── */
QLineEdit {
    background: rgba(255, 255, 255, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.8);
    border-radius: 10px;
    padding: 7px 12px;
    color: #1a1a2e;
    selection-background-color: rgba(100, 80, 220, 0.25);
    min-height: 32px;
}
QLineEdit:focus {
    background: rgba(255, 255, 255, 0.78);
    border: 1.5px solid rgba(100, 80, 220, 0.55);
}
QLineEdit:disabled {
    background: rgba(220, 220, 235, 0.35);
    color: #aaaacc;
}
QLineEdit[readOnly="true"] {
    background: rgba(240, 240, 248, 0.45);
    color: #6666aa;
}

/* ── QTextEdit ── */
QTextEdit {
    background: rgba(255, 255, 255, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.75);
    border-radius: 10px;
    padding: 8px;
    color: #1a1a2e;
    selection-background-color: rgba(100, 80, 220, 0.2);
}
QTextEdit:focus {
    background: rgba(255, 255, 255, 0.75);
    border: 1.5px solid rgba(100, 80, 220, 0.5);
}

/* ── QComboBox ── */
QComboBox {
    background: rgba(255, 255, 255, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.8);
    border-radius: 10px;
    padding: 7px 32px 7px 12px;
    color: #1a1a2e;
    min-height: 32px;
}
QComboBox:hover {
    background: rgba(255, 255, 255, 0.78);
    border-color: rgba(100, 80, 220, 0.45);
}
QComboBox::drop-down {
    border: none;
    width: 28px;
}
QComboBox::down-arrow {
    image: none;
    width: 0;
    height: 0;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #6666aa;
    margin-right: 10px;
}
QComboBox QAbstractItemView {
    background: rgba(240, 238, 255, 0.97);
    border: 1px solid rgba(200, 190, 255, 0.7);
    border-radius: 10px;
    padding: 4px;
    selection-background-color: rgba(100, 80, 220, 0.18);
    selection-color: #1a1a2e;
    outline: none;
}
QComboBox QAbstractItemView::item {
    padding: 7px 12px;
    border-radius: 6px;
    min-height: 28px;
}

/* ── QSpinBox ── */
QSpinBox {
    background: rgba(255, 255, 255, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.8);
    border-radius: 10px;
    padding: 7px 12px;
    color: #1a1a2e;
    min-height: 32px;
}
QSpinBox:focus {
    background: rgba(255, 255, 255, 0.78);
    border: 1.5px solid rgba(100, 80, 220, 0.55);
}
QSpinBox::up-button, QSpinBox::down-button {
    background: rgba(200, 190, 255, 0.35);
    border: none;
    width: 20px;
    border-radius: 4px;
    margin: 2px;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background: rgba(180, 165, 255, 0.55);
}

/* ── QCheckBox ── */
QCheckBox {
    spacing: 8px;
    color: #2d2d4e;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 5px;
    border: 1.5px solid rgba(160, 145, 220, 0.6);
    background: rgba(255, 255, 255, 0.55);
}
QCheckBox::indicator:hover {
    border-color: rgba(100, 80, 220, 0.7);
    background: rgba(255, 255, 255, 0.8);
}
QCheckBox::indicator:checked {
    background: rgba(100, 80, 220, 0.8);
    border-color: rgba(100, 80, 220, 0.9);
    image: none;
}
QCheckBox::indicator:checked:hover {
    background: rgba(110, 90, 235, 0.9);
}

/* ── QRadioButton ── */
QRadioButton {
    spacing: 8px;
    color: #2d2d4e;
}
QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border-radius: 9px;
    border: 1.5px solid rgba(160, 145, 220, 0.6);
    background: rgba(255, 255, 255, 0.55);
}
QRadioButton::indicator:hover {
    border-color: rgba(100, 80, 220, 0.7);
}
QRadioButton::indicator:checked {
    background: rgba(100, 80, 220, 0.8);
    border-color: rgba(100, 80, 220, 0.9);
}

/* ── QSlider ── */
QSlider::groove:horizontal {
    height: 4px;
    background: rgba(200, 190, 240, 0.5);
    border-radius: 2px;
}
QSlider::sub-page:horizontal {
    background: rgba(100, 80, 220, 0.65);
    border-radius: 2px;
}
QSlider::handle:horizontal {
    width: 18px;
    height: 18px;
    margin: -7px 0;
    border-radius: 9px;
    background: rgba(255, 255, 255, 0.92);
    border: 1.5px solid rgba(100, 80, 220, 0.55);
}
QSlider::handle:horizontal:hover {
    background: #ffffff;
    border-color: rgba(100, 80, 220, 0.85);
}

/* ── QProgressBar ── */
QProgressBar {
    background: rgba(200, 195, 230, 0.4);
    border: none;
    border-radius: 6px;
    height: 10px;
    text-align: center;
    color: transparent;
}
QProgressBar::chunk {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(100, 80, 220, 0.7),
        stop:1 rgba(160, 100, 240, 0.8)
    );
    border-radius: 6px;
}

/* ── QTableWidget ── */
QTableWidget {
    background: rgba(255, 255, 255, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.7);
    border-radius: 12px;
    gridline-color: rgba(200, 190, 230, 0.4);
    selection-background-color: rgba(100, 80, 220, 0.12);
    selection-color: #1a1a2e;
    alternate-background-color: rgba(240, 238, 255, 0.3);
}
QTableWidget::item {
    padding: 6px 10px;
    border: none;
    color: #2d2d4e;
}
QTableWidget::item:selected {
    background: rgba(100, 80, 220, 0.15);
    color: #1a1a2e;
}
QHeaderView::section {
    background: rgba(230, 225, 255, 0.5);
    border: none;
    border-right: 1px solid rgba(200, 190, 240, 0.4);
    border-bottom: 1px solid rgba(200, 190, 240, 0.5);
    padding: 8px 10px;
    color: #4a4a7a;
    font-weight: 600;
    font-size: 12px;
}
QHeaderView::section:first {
    border-top-left-radius: 12px;
}
QHeaderView::section:last {
    border-top-right-radius: 12px;
    border-right: none;
}

/* ── QScrollBar ── */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: rgba(150, 130, 210, 0.4);
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: rgba(130, 110, 200, 0.65);
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal {
    background: transparent;
    height: 8px;
}
QScrollBar::handle:horizontal {
    background: rgba(150, 130, 210, 0.4);
    border-radius: 4px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover {
    background: rgba(130, 110, 200, 0.65);
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

/* ── QTabWidget ── */
QTabWidget::pane {
    background: rgba(255, 255, 255, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.75);
    border-radius: 0 12px 12px 12px;
    padding: 12px;
}
QTabBar::tab {
    background: rgba(220, 215, 250, 0.4);
    border: 1px solid rgba(220, 215, 255, 0.6);
    border-bottom: none;
    border-radius: 8px 8px 0 0;
    padding: 7px 18px;
    margin-right: 3px;
    color: #5a5a8a;
    font-weight: 500;
}
QTabBar::tab:selected {
    background: rgba(255, 255, 255, 0.75);
    color: #2d2d4e;
    font-weight: 600;
    border-color: rgba(200, 190, 255, 0.7);
}
QTabBar::tab:hover:!selected {
    background: rgba(235, 232, 255, 0.6);
}

/* ── QStatusBar ── */
QStatusBar {
    background: rgba(255, 255, 255, 0.4);
    border-top: 1px solid rgba(255, 255, 255, 0.6);
    color: #7777aa;
    font-size: 12px;
}

/* ── QToolTip ── */
QToolTip {
    background: rgba(245, 243, 255, 0.97);
    border: 1px solid rgba(200, 190, 255, 0.8);
    border-radius: 8px;
    padding: 5px 10px;
    color: #2d2d4e;
    font-size: 12px;
}

"""


# ── 辅助：毛玻璃卡片容器 ──────────────────────────────────────────────────

def glass_card(parent=None) -> QFrame:
    """返回一个带毛玻璃样式的 QFrame 容器"""
    f = QFrame(parent)
    f.setObjectName("card")
    return f


# ── 主窗口（展示所有组件）────────────────────────────────────────────────

class DemoWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Frosted Glass — 组件样例")
        self.setMinimumSize(840, 700)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.setCentralWidget(scroll)

        container = QWidget()
        scroll.setWidget(container)
        root = QVBoxLayout(container)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(20)

        # 标题
        title = QLabel("毛玻璃组件样例")
        title.setObjectName("heading")
        subtitle = QLabel("PySide6 · 纯 QSS · 三平台通用")
        subtitle.setObjectName("muted")
        root.addWidget(title)
        root.addWidget(subtitle)

        # ── 按钮组 ──
        btn_group = QGroupBox("按钮 QPushButton")
        bg = QHBoxLayout(btn_group)
        bg.setSpacing(10)
        b1 = QPushButton("默认按钮")
        b2 = QPushButton("主色按钮"); b2.setObjectName("primary")
        b3 = QPushButton("危险按钮"); b3.setObjectName("danger")
        b4 = QPushButton("幽灵按钮"); b4.setObjectName("ghost")
        b5 = QPushButton("禁用状态"); b5.setEnabled(False)
        for b in (b1, b2, b3, b4, b5):
            bg.addWidget(b)
        bg.addStretch()
        root.addWidget(btn_group)

        # ── 输入组 ──
        input_group = QGroupBox("输入 QLineEdit / QSpinBox / QComboBox")
        ig = QGridLayout(input_group)
        ig.setSpacing(10)

        le1 = QLineEdit(); le1.setPlaceholderText("普通输入框")
        le2 = QLineEdit(); le2.setPlaceholderText("焦点时高亮边框，点击试试")
        le3 = QLineEdit("只读内容"); le3.setReadOnly(True)
        le4 = QLineEdit(); le4.setPlaceholderText("禁用状态"); le4.setEnabled(False)

        spin = QSpinBox(); spin.setRange(0, 100); spin.setValue(42)

        combo = QComboBox()
        combo.addItems(["选项 Alpha", "选项 Beta", "选项 Gamma", "选项 Delta"])

        ig.addWidget(QLabel("普通"), 0, 0); ig.addWidget(le1, 0, 1)
        ig.addWidget(QLabel("焦点"), 1, 0); ig.addWidget(le2, 1, 1)
        ig.addWidget(QLabel("只读"), 2, 0); ig.addWidget(le3, 2, 1)
        ig.addWidget(QLabel("禁用"), 3, 0); ig.addWidget(le4, 3, 1)
        ig.addWidget(QLabel("数字"), 0, 2); ig.addWidget(spin, 0, 3)
        ig.addWidget(QLabel("下拉"), 1, 2); ig.addWidget(combo, 1, 3)
        ig.setColumnStretch(1, 1); ig.setColumnStretch(3, 1)
        root.addWidget(input_group)

        # ── 多行文本 ──
        te_group = QGroupBox("多行文本 QTextEdit")
        tg = QVBoxLayout(te_group)
        te = QTextEdit()
        te.setPlaceholderText("在这里输入多行内容……")
        te.setFixedHeight(90)
        tg.addWidget(te)
        root.addWidget(te_group)

        # ── 开关类 ──
        toggle_group = QGroupBox("选择 QCheckBox / QRadioButton")
        tog = QHBoxLayout(toggle_group)
        tog.setSpacing(20)
        cb1 = QCheckBox("选项 A"); cb1.setChecked(True)
        cb2 = QCheckBox("选项 B")
        cb3 = QCheckBox("禁用"); cb3.setEnabled(False)
        rb1 = QRadioButton("单选 1"); rb1.setChecked(True)
        rb2 = QRadioButton("单选 2")
        rb3 = QRadioButton("单选 3")
        for w in (cb1, cb2, cb3, rb1, rb2, rb3):
            tog.addWidget(w)
        tog.addStretch()
        root.addWidget(toggle_group)

        # ── 滑块 + 进度条 ──
        sp_group = QGroupBox("滑块 QSlider / 进度条 QProgressBar")
        sg = QVBoxLayout(sp_group)
        sg.setSpacing(14)

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(0, 100); slider.setValue(65)
        self.progress = QProgressBar()
        self.progress.setValue(65)
        slider.valueChanged.connect(self.progress.setValue)

        sg.addWidget(QLabel("拖动滑块同步更新进度条"))
        sg.addWidget(slider)
        sg.addWidget(self.progress)
        root.addWidget(sp_group)

        # ── 表格 ──
        table_group = QGroupBox("表格 QTableWidget")
        tbl_layout = QVBoxLayout(table_group)
        table = QTableWidget(5, 4)
        table.setHorizontalHeaderLabels(["名称", "状态", "数量", "备注"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setAlternatingRowColors(True)
        table.setFixedHeight(190)
        sample = [
            ("Python",     "✓ 正常", "128", "主语言"),
            ("Playwright", "✓ 正常", "32",  "自动化"),
            ("PySide6",    "✓ 正常", "8",   "GUI 框架"),
            ("QDarkStyle", "○ 可选", "1",   "主题库"),
            ("asyncio",    "✓ 正常", "∞",   "内置"),
        ]
        for r, row in enumerate(sample):
            for c, val in enumerate(row):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                table.setItem(r, c, item)
        tbl_layout.addWidget(table)
        root.addWidget(table_group)

        # ── 标签页 ──
        tab_widget = QTabWidget()
        for name, content in [
            ("概览", "这是概览标签页的内容区域"),
            ("日志", "这是日志标签页的内容区域"),
            ("设置", "这是设置标签页的内容区域"),
        ]:
            w = QWidget()
            lbl = QLabel(content)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setObjectName("muted")
            QVBoxLayout(w).addWidget(lbl)
            tab_widget.addTab(w, name)
        root.addWidget(tab_widget)

        root.addStretch()

        # 状态栏
        from PySide6.QtWidgets import QStatusBar
        sb = QStatusBar()
        sb.showMessage("组件样例已加载  ·  PySide6 + 纯 QSS 毛玻璃主题")
        self.setStatusBar(sb)


# ── 入口 ─────────────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)

    # 直接应用毛玻璃 QSS，不依赖任何第三方主题库
    app.setStyleSheet(FROSTED_QSS)

    win = DemoWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()