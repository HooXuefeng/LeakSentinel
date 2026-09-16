#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import sys
import traceback
from pathlib import Path

from PySide6.QtCore import Qt, Signal, QObject, QThread, QPoint, QRectF, QSettings
from PySide6.QtGui import QColor, QFont, QIcon, QKeySequence, QShortcut, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QComboBox, QCheckBox, QPlainTextEdit,
    QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox, QStackedWidget,
    QFrame, QProgressBar, QHeaderView, QSplitter, QListWidget, QListWidgetItem,
    QDialog, QDialogButtonBox, QFormLayout, QSpinBox, QAbstractSpinBox, QAbstractItemView,
    QSizePolicy, QToolButton
)

from snowlens_core import (
    SnowLensScanner, ScanBundle, Rule, builtin_rules, scan_local_files,
    export_json, export_csv, export_html, export_sources, export_snowedge,
    save_project, load_project, PRODUCT_VERSION,
)


def resource_path(relative_path):
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / relative_path


LIGHT = {
    "bg": "#F6F8FC",
    "sidebar": "#FFFFFF",
    "sidebar_hover": "#F3F5FF",
    "sidebar_active": "#EEF2FF",
    "top": "#FFFFFF",
    "surface": "#FFFFFF",
    "surface_soft": "#F8FAFD",
    "input": "#F8FAFD",
    "separator": "#DCE3EE",
    "text": "#17213A",
    "muted": "#64748B",
    "faint": "#8491A4",
    "accent": "#4F46E5",
    "accent_soft": "#EEF2FF",
    "success": "#14B88A",
    "warning": "#B45309",
    "danger": "#BE123C",
    "info": "#0369A1",
    "code": "#F3F6FB",
}

DARK = {
    "bg": "#1B2033",
    "sidebar": "#20263B",
    "sidebar_hover": "#2B324A",
    "sidebar_active": "#34375F",
    "top": "#20263B",
    "surface": "#242A40",
    "surface_soft": "#2A3047",
    "input": "#2A3047",
    "separator": "#3D4663",
    "text": "#F2F4FF",
    "muted": "#B4BDD4",
    "faint": "#8994AF",
    "accent": "#8B83FF",
    "accent_soft": "#34375F",
    "success": "#38D6AA",
    "warning": "#F0B35C",
    "danger": "#F0788E",
    "info": "#66BCEB",
    "code": "#20263B",
}


def build_qss(c, scale=1.0):
    qss = f"""
    QMainWindow, QWidget {{
        background: {c['bg']};
        color: {c['text']};
        font-family: "Microsoft YaHei UI", "Segoe UI";
        font-size: 11pt;
    }}

    QLabel {{
        background: transparent;
        border: none;
    }}

    QFrame#titlebar {{
        background: {c['sidebar']};
        border: none;
    }}

    QLabel#titlebarName {{
        color: {c['text']};
        font-size: 9.5pt;
        font-weight: 600;
    }}

    QToolButton#windowButton {{
        background: transparent;
        color: {c['muted']};
        border: none;
        border-radius: 3px;
        min-width: 32px;
        min-height: 24px;
    }}

    QToolButton#windowButton:hover {{
        background: {c['sidebar_hover']};
        color: {c['text']};
    }}

    QToolButton#closeButton {{
        background: transparent;
        color: {c['muted']};
        border: none;
        border-radius: 3px;
        min-width: 32px;
        min-height: 24px;
    }}

    QToolButton#closeButton:hover {{
        background: {c['danger']};
        color: #FFFFFF;
    }}

    QFrame#sidebar {{
        background: {c['sidebar']};
        border: none;
    }}

    QLabel#brand {{
        color: {c['text']};
        font-size: 14pt;
        font-weight: 700;
    }}

    QLabel#brandSub {{
        color: {c['muted']};
        font-size: 9.5pt;
    }}

    QLabel#sectionLabel {{
        color: {c['faint']};
        font-size: 9.2pt;
        font-weight: 600;
    }}

    QPushButton#nav {{
        background: transparent;
        color: {c['muted']};
        border: none;
        border-radius: 5px;
        padding: 8px 10px;
        text-align: left;
    }}

    QPushButton#nav:hover {{
        background: {c['sidebar_hover']};
        color: {c['text']};
    }}

    QPushButton#navActive {{
        background: {c['sidebar_active']};
        color: {c['text']};
        border: none;
        border-radius: 5px;
        padding: 8px 10px;
        text-align: left;
        font-weight: 600;
    }}

    QFrame#commandbar {{
        background: {c['top']};
        border: none;
        border-bottom: 1px solid {c['separator']};
    }}

    QLabel#pagePath {{
        color: {c['muted']};
        font-size: 9.5pt;
    }}

    QLabel#pageTitle {{
        color: {c['text']};
        font-size: 15pt;
        font-weight: 650;
    }}

    QLabel#subtitle {{
        color: {c['muted']};
        font-size: 10pt;
    }}

    QLabel#metricLabel {{
        color: {c['muted']};
        font-size: 9.5pt;
    }}

    QLabel#metricValue {{
        color: {c['text']};
        font-size: 19pt;
        font-weight: 680;
    }}

    QLabel#inspectorLabel {{
        color: {c['faint']};
        font-size: 9.2pt;
        font-weight: 600;
    }}

    QLabel#inspectorValue {{
        color: {c['text']};
        font-size: 10pt;
    }}

    QLabel#emptyTitle {{
        color: {c['text']};
        font-size: 11pt;
        font-weight: 600;
    }}

    QLabel#muted {{
        color: {c['muted']};
    }}

    QFrame#hairline {{
        background: {c['separator']};
        border: none;
        min-height: 1px;
        max-height: 1px;
    }}

    QFrame#vHairline {{
        background: {c['separator']};
        border: none;
        min-width: 1px;
        max-width: 1px;
    }}

    QPushButton {{
        background: {c['surface_soft']};
        color: {c['text']};
        border: none;
        border-radius: 5px;
        padding: 7px 12px;
        min-height: 26px;
    }}

    QPushButton:hover {{
        background: {c['sidebar_hover']};
    }}

    QPushButton#primary {{
        background: {c['accent']};
        color: #FFFFFF;
        border: none;
        border-radius: 5px;
        padding: 7px 13px;
        font-weight: 600;
    }}

    QPushButton#primary:hover {{
        background: {c['success']};
        color: #FFFFFF;
    }}

    QPushButton#link {{
        background: transparent;
        color: {c['muted']};
        border: none;
        padding: 3px 0;
        text-align: left;
    }}

    QPushButton#link:hover {{
        color: {c['text']};
        background: transparent;
    }}

    QLineEdit, QComboBox, QSpinBox {{
        background: {c['input']};
        color: {c['text']};
        border: none;
        border-radius: 5px;
        padding: 7px 9px;
        min-height: 26px;
        selection-background-color: {c['accent']};
        selection-color: #FFFFFF;
    }}

    QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{
        background: {c['surface_soft']};
    }}

    QSpinBox#stepField {{
        padding-right: 2px;
        min-width: 72px;
    }}

    QFrame#stepperHost {{
        background: transparent;
        border: none;
    }}

    QToolButton#stepperBtn {{
        background: {c['surface_soft']};
        color: {c['muted']};
        border: none;
        border-radius: 4px;
        min-width: 24px;
        max-width: 24px;
        min-height: 16px;
        max-height: 16px;
        font-size: 9pt;
        font-weight: 600;
        padding: 0px;
    }}

    QToolButton#stepperBtn:hover {{
        background: {c['sidebar_hover']};
        color: {c['text']};
    }}

    QToolButton#stepperBtn:pressed {{
        background: {c['sidebar_active']};
        color: {c['text']};
    }}

    QPlainTextEdit {{
        background: {c['code']};
        color: {c['text']};
        border: none;
        border-radius: 4px;
        padding: 9px;
        selection-background-color: {c['accent']};
        selection-color: #FFFFFF;
    }}

    QCheckBox {{
        spacing: 7px;
        background: transparent;
        color: {c['text']};
    }}

    QCheckBox::indicator {{
        width: 14px;
        height: 14px;
        background: {c['input']};
        border: none;
        border-radius: 3px;
    }}

    QCheckBox::indicator:checked {{
        background: {c['accent']};
    }}

    QTableWidget {{
        background: transparent;
        color: {c['text']};
        border: none;
        border-radius: 0px;
        gridline-color: transparent;
        selection-background-color: {c['sidebar_active']};
        selection-color: {c['text']};
        alternate-background-color: transparent;
    }}

    QTableWidget::item {{
        border-bottom: 1px solid {c['separator']};
        padding: 6px 7px;
    }}

    QHeaderView::section {{
        background: transparent;
        color: {c['faint']};
        border: none;
        border-bottom: 1px solid {c['separator']};
        padding: 7px 7px;
        font-size: 9.5pt;
        font-weight: 600;
    }}

    QListWidget {{
        background: transparent;
        color: {c['text']};
        border: none;
        outline: none;
    }}

    QListWidget::item {{
        padding: 8px 8px;
        border-bottom: 1px solid {c['separator']};
    }}

    QListWidget::item:selected {{
        background: {c['sidebar_active']};
        color: {c['text']};
    }}

    QProgressBar {{
        background: {c['input']};
        border: none;
        border-radius: 2px;
        height: 5px;
        color: transparent;
    }}

    QProgressBar::chunk {{
        background: {c['accent']};
        border-radius: 2px;
    }}

    QSplitter::handle {{
        background: {c['separator']};
        width: 1px;
        height: 1px;
    }}

    QMessageBox, QDialog {{
        background: {c['surface']};
        color: {c['text']};
    }}

    QMessageBox QLabel {{
        color: {c['text']};
        min-width: 320px;
    }}
    """
    return re.sub(
        r"font-size:\s*([0-9.]+)pt",
        lambda match: f"font-size: {float(match.group(1)) * scale:.2f}pt",
        qss,
    )


class TitleBar(QFrame):
    def __init__(self, window):
        super().__init__(window)
        self.window_ref = window
        self.drag_pos = None
        self.setObjectName("titlebar")
        self.setFixedHeight(34)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 4, 6, 4)
        lay.setSpacing(4)

        icon = QLabel()
        icon.setPixmap(QPixmap(str(resource_path("assets/snowlens-icon.png"))).scaled(
            20, 20, Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))
        icon.setFixedSize(22, 22)
        lay.addWidget(icon)

        name = QLabel("SnowLens")
        name.setObjectName("titlebarName")
        lay.addWidget(name)

        version = QLabel(f"v{PRODUCT_VERSION}")
        version.setObjectName("muted")
        lay.addWidget(version)

        lay.addStretch()

        minimize = QToolButton()
        minimize.setObjectName("windowButton")
        minimize.setText("—")
        minimize.clicked.connect(self.window_ref.showMinimized)
        lay.addWidget(minimize)

        self.maximize = QToolButton()
        self.maximize.setObjectName("windowButton")
        self.maximize.setText("□")
        self.maximize.clicked.connect(self.toggle_maximize)
        lay.addWidget(self.maximize)

        close = QToolButton()
        close.setObjectName("closeButton")
        close.setText("×")
        close.clicked.connect(self.window_ref.close)
        lay.addWidget(close)

    def toggle_maximize(self):
        if self.window_ref.isMaximized():
            self.window_ref.showNormal()
            self.maximize.setText("□")
        else:
            self.window_ref.showMaximized()
            self.maximize.setText("❐")

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.toggle_maximize()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and not self.window_ref.isMaximized():
            self.drag_pos = event.globalPosition().toPoint() - self.window_ref.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if (
            self.drag_pos is not None
            and event.buttons() & Qt.LeftButton
            and not self.window_ref.isMaximized()
        ):
            self.window_ref.move(event.globalPosition().toPoint() - self.drag_pos)

    def mouseReleaseEvent(self, event):
        self.drag_pos = None


class PipelineWidget(QWidget):
    """Compact flow visualization used as context, not as a dashboard centerpiece."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.colors = {}
        self.counts = [0, 0, 0, 0, 0]
        self.labels = ["Page", "JS", "Map", "Source", "Finding"]
        self.setMinimumHeight(105)
        self.setMaximumHeight(130)

    def set_data(self, colors, counts):
        self.colors = dict(colors)
        self.counts = [max(0, int(v)) for v in counts]
        self.update()

    def paintEvent(self, event):
        if not self.colors:
            return

        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        r = self.rect().adjusted(10, 10, -10, -8)
        text = QColor(self.colors["text"])
        muted = QColor(self.colors["muted"])
        line = QColor(self.colors["separator"])
        accent = [
            QColor(self.colors["accent"]),
            QColor(self.colors["info"]),
            QColor("#9992A6"),
            QColor(self.colors["success"]),
            QColor(self.colors["danger"]),
        ]

        n = len(self.labels)
        step = r.width() / n
        y = r.top() + 48

        p.fillRect(QRectF(r.left() + step * .45, y, r.width() - step * .9, 2), line)

        value_font = QFont("Microsoft YaHei UI", 13, QFont.DemiBold)
        label_font = QFont("Segoe UI", 8)

        for i, (label, value, color) in enumerate(zip(self.labels, self.counts, accent)):
            cx = r.left() + step * (i + .5)

            p.fillRect(QRectF(cx - 12, y - 3, 24, 8), color)

            p.setPen(text)
            p.setFont(value_font)
            p.drawText(QRectF(cx - step / 2, r.top(), step, 24), Qt.AlignCenter, str(value))

            p.setPen(muted)
            p.setFont(label_font)
            p.drawText(QRectF(cx - step / 2, y + 18, step, 20), Qt.AlignCenter, label)




class StepSpinBox(QWidget):
    """A cleaner numeric input with custom +/- controls."""

    valueChanged = Signal(int)

    def __init__(self, minimum=0, maximum=9999, value=0, parent=None):
        super().__init__(parent)

        wrap = QHBoxLayout(self)
        wrap.setContentsMargins(0, 0, 0, 0)
        wrap.setSpacing(6)

        self.spin = QSpinBox()
        self.spin.setButtonSymbols(QAbstractSpinBox.NoButtons)
        self.spin.setObjectName("stepField")
        self.spin.setAlignment(Qt.AlignCenter)
        self.spin.setMinimumWidth(84)
        self.spin.setRange(minimum, maximum)
        self.spin.setValue(value)
        self.spin.valueChanged.connect(self.valueChanged.emit)
        wrap.addWidget(self.spin, 1)

        controls = QFrame()
        controls.setObjectName("stepperHost")
        controls.setFixedWidth(24)

        cl = QVBoxLayout(controls)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(4)

        self.btn_up = QToolButton()
        self.btn_up.setObjectName("stepperBtn")
        self.btn_up.setText("＋")
        self.btn_up.setAutoRaise(False)
        self.btn_up.clicked.connect(self.stepUp)

        self.btn_down = QToolButton()
        self.btn_down.setObjectName("stepperBtn")
        self.btn_down.setText("－")
        self.btn_down.setAutoRaise(False)
        self.btn_down.clicked.connect(self.stepDown)

        cl.addWidget(self.btn_up)
        cl.addWidget(self.btn_down)
        wrap.addWidget(controls)

    def value(self):
        return self.spin.value()

    def setValue(self, value):
        self.spin.setValue(value)

    def setRange(self, minimum, maximum):
        self.spin.setRange(minimum, maximum)

    def setMinimum(self, minimum):
        self.spin.setMinimum(minimum)

    def setMaximum(self, maximum):
        self.spin.setMaximum(maximum)

    def stepUp(self):
        self.spin.stepUp()

    def stepDown(self):
        self.spin.stepDown()


class ScanWorker(QObject):
    log = Signal(str)
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, scanner):
        super().__init__()
        self.scanner = scanner

    def run(self):
        try:
            bundle = self.scanner.scan(lambda kind, msg: self.log.emit(msg))
            self.done.emit(bundle)
        except Exception as e:
            self.failed.emit(str(e))


class RuleDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("添加自定义规则")
        self.resize(560, 420)
        form = QFormLayout(self)

        self.name = QLineEdit("Custom pattern")
        self.rule_id = QLineEdit("custom.rule")

        self.category = QComboBox()
        self.category.addItems(["secret", "pii", "endpoint", "infrastructure", "debug", "custom"])

        self.severity = QComboBox()
        self.severity.addItems(["info", "low", "medium", "high"])

        self.regex = QPlainTextEdit()
        self.regex.setPlaceholderText(r'例如：api[_-]?key\s*[:=]\s*["\']([^"\']+)')
        self.regex.setMaximumHeight(120)

        self.mask = QCheckBox("遮罩匹配值")
        self.recommendation = QLineEdit("Review the finding manually.")

        form.addRow("名称", self.name)
        form.addRow("规则 ID", self.rule_id)
        form.addRow("分类", self.category)
        form.addRow("等级", self.severity)
        form.addRow("Regex", self.regex)
        form.addRow("", self.mask)
        form.addRow("修复建议", self.recommendation)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)


class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"SnowLens v{PRODUCT_VERSION}")
        self.setWindowIcon(QIcon(str(resource_path("assets/snowlens-icon.ico"))))
        self.resize(1500, 900)
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self.setAcceptDrops(True)

        self.settings = QSettings("SnowPeak", "SnowLens")
        self.theme = str(self.settings.value("theme", "light"))
        if self.theme not in ("light", "dark"):
            self.theme = "light"
        try:
            self.ui_scale = float(self.settings.value("ui_scale", 1.0))
        except (TypeError, ValueError):
            self.ui_scale = 1.0
        if self.ui_scale not in (0.9, 1.0, 1.1, 1.2, 1.3):
            self.ui_scale = 1.0
        self.colors = DARK if self.theme == "dark" else LIGHT

        self.bundle = ScanBundle(target="", started_at="")
        self.custom_rules = []
        self.local_files = []

        self.build_ui()
        self.theme_btn.setText("浅色" if self.theme == "dark" else "深色")
        self.apply_theme()
        self.show_page("工作台")

        self.fullscreen_shortcut = QShortcut(QKeySequence("F11"), self)
        self.fullscreen_shortcut.activated.connect(self.toggle_fullscreen)

    def apply_theme(self):
        self.setStyleSheet(build_qss(self.colors, self.ui_scale))
        self.refresh_overview()
        self.refresh_findings()
        self.refresh_resources()

    def toggle_theme(self):
        self.theme = "dark" if self.theme == "light" else "light"
        self.colors = DARK if self.theme == "dark" else LIGHT
        self.settings.setValue("theme", self.theme)
        self.apply_theme()
        self.theme_btn.setText("浅色" if self.theme == "dark" else "深色")

    def change_ui_scale(self, value):
        try:
            scale = int(str(value).replace("%", "")) / 100
        except ValueError:
            scale = 1.0
        if scale not in (0.9, 1.0, 1.1, 1.2, 1.3):
            scale = 1.0
        self.ui_scale = scale
        self.settings.setValue("ui_scale", scale)
        self.apply_theme()

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showMaximized()
        else:
            self.showFullScreen()

    def build_ui(self):
        outer_root = QWidget()
        self.setCentralWidget(outer_root)
        root = QVBoxLayout(outer_root)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.titlebar = TitleBar(self)
        root.addWidget(self.titlebar)

        workspace = QWidget()
        work = QHBoxLayout(workspace)
        work.setContentsMargins(0, 0, 0, 0)
        work.setSpacing(0)

        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(220)

        side = QVBoxLayout(self.sidebar)
        side.setContentsMargins(14, 18, 14, 14)
        side.setSpacing(3)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(9)
        brand_icon = QLabel()
        brand_icon.setPixmap(QPixmap(str(resource_path("assets/snowlens-icon.png"))).scaled(
            34, 34, Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))
        brand_icon.setFixedSize(36, 36)
        brand_row.addWidget(brand_icon)
        brand = QLabel("SnowLens")
        brand.setObjectName("brand")
        brand_row.addWidget(brand, 1)
        side.addLayout(brand_row)

        brand_sub = QLabel("前端源码与暴露分析")
        brand_sub.setObjectName("brandSub")
        side.addWidget(brand_sub)
        side.addSpacing(18)

        section = QLabel("WORKSPACE")
        section.setObjectName("sectionLabel")
        side.addWidget(section)
        side.addSpacing(4)

        self.nav = {}
        for name in ["工作台", "扫描", "资源", "发现", "源码", "规则"]:
            btn = QPushButton(name)
            btn.setObjectName("nav")
            btn.clicked.connect(lambda checked=False, n=name: self.show_page(n))
            side.addWidget(btn)
            self.nav[name] = btn

        side.addSpacing(14)

        settings_section = QLabel("SYSTEM")
        settings_section.setObjectName("sectionLabel")
        side.addWidget(settings_section)
        side.addSpacing(4)

        settings = QPushButton("项目设置")
        settings.setObjectName("nav")
        settings.clicked.connect(lambda: self.show_page("项目设置"))
        side.addWidget(settings)
        self.nav["项目设置"] = settings

        side.addStretch()

        self.scope_label = QLabel("Passive · Same-origin")
        self.scope_label.setObjectName("brandSub")
        side.addWidget(self.scope_label)

        work.addWidget(self.sidebar)

        # Main
        main = QWidget()
        main_lay = QVBoxLayout(main)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        self.commandbar = QFrame()
        self.commandbar.setObjectName("commandbar")
        self.commandbar.setFixedHeight(58)

        cb = QHBoxLayout(self.commandbar)
        cb.setContentsMargins(18, 9, 18, 9)
        cb.setSpacing(10)

        self.page_path = QLabel("Workspace / 工作台")
        self.page_path.setObjectName("pagePath")
        self.page_path.setMinimumWidth(125)
        cb.addWidget(self.page_path)

        self.target = QLineEdit()
        self.target.setPlaceholderText("https://example.com/")
        self.target.setMinimumWidth(440)
        cb.addWidget(self.target, 1)

        run_btn = QPushButton("运行")
        run_btn.setObjectName("primary")
        run_btn.clicked.connect(self.start_scan)
        cb.addWidget(run_btn)

        self.top_status = QLabel("就绪")
        self.top_status.setObjectName("muted")
        cb.addWidget(self.top_status)

        self.theme_btn = QPushButton("深色")
        self.theme_btn.clicked.connect(self.toggle_theme)
        cb.addWidget(self.theme_btn)

        self.scale_combo = QComboBox()
        self.scale_combo.setToolTip("显示大小")
        self.scale_combo.addItems(["90%", "100%", "110%", "120%", "130%"])
        self.scale_combo.setCurrentText(f"{int(self.ui_scale * 100)}%")
        self.scale_combo.currentTextChanged.connect(self.change_ui_scale)
        cb.addWidget(self.scale_combo)

        main_lay.addWidget(self.commandbar)

        self.stack = QStackedWidget()
        main_lay.addWidget(self.stack, 1)
        work.addWidget(main, 1)

        root.addWidget(workspace, 1)

        self.pages = {}
        for name in ["工作台", "扫描", "资源", "发现", "源码", "规则", "项目设置"]:
            page = QWidget()
            self.pages[name] = page
            self.stack.addWidget(page)

        self.build_overview()
        self.build_scan_page()
        self.build_resources_page()
        self.build_findings_page()
        self.build_sources_page()
        self.build_rules_page()
        self.build_project_page()

    def line(self):
        f = QFrame()
        f.setObjectName("hairline")
        return f

    def vline(self):
        f = QFrame()
        f.setObjectName("vHairline")
        return f

    def page_layout(self, page):
        lay = QVBoxLayout(page)
        lay.setContentsMargins(22, 18, 22, 20)
        lay.setSpacing(12)
        return lay

    def section_header(self, title, subtitle="", action=None):
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        left = QVBoxLayout()
        left.setContentsMargins(0, 0, 0, 0)
        left.setSpacing(2)

        title_label = QLabel(title)
        title_label.setObjectName("pageTitle")
        left.addWidget(title_label)

        if subtitle:
            sub = QLabel(subtitle)
            sub.setObjectName("subtitle")
            left.addWidget(sub)

        lay.addLayout(left)
        lay.addStretch()

        if action:
            lay.addWidget(action)

        return w

    def show_page(self, name):
        if name not in self.pages:
            raise KeyError(name)

        self.stack.setCurrentWidget(self.pages[name])
        self.page_path.setText(f"Workspace / {name}")

        for nav_name, button in self.nav.items():
            button.setObjectName("navActive" if nav_name == name else "nav")
            button.style().unpolish(button)
            button.style().polish(button)
            button.update()

        if name == "工作台":
            self.refresh_overview()
        elif name == "资源":
            self.refresh_resources()
        elif name == "发现":
            self.refresh_findings()
        elif name == "源码":
            self.refresh_sources()
        elif name == "规则":
            self.refresh_rules()

    # ------------------------------------------------------------------
    # Overview
    # ------------------------------------------------------------------
    def build_overview(self):
        lay = self.page_layout(self.pages["工作台"])

        header = QHBoxLayout()
        header.setSpacing(24)

        target_wrap = QVBoxLayout()
        target_wrap.setSpacing(3)
        self.overview_target = QLabel("未选择目标")
        self.overview_target.setObjectName("pageTitle")
        target_wrap.addWidget(self.overview_target)

        self.overview_meta = QLabel("尚未运行分析")
        self.overview_meta.setObjectName("subtitle")
        target_wrap.addWidget(self.overview_meta)
        header.addLayout(target_wrap, 1)

        self.overview_metrics = {}
        for key, title in [
            ("resources", "资源"),
            ("source_maps", "Source Map"),
            ("sources", "源码"),
            ("findings", "发现"),
        ]:
            block = QWidget()
            bl = QVBoxLayout(block)
            bl.setContentsMargins(0, 0, 0, 0)
            bl.setSpacing(0)

            t = QLabel(title)
            t.setObjectName("metricLabel")
            v = QLabel("0")
            v.setObjectName("metricValue")

            bl.addWidget(t)
            bl.addWidget(v)
            self.overview_metrics[key] = v
            header.addWidget(block)

        lay.addLayout(header)
        lay.addWidget(self.line())

        body = QSplitter(Qt.Horizontal)
        body.setChildrenCollapsible(False)

        # Main list
        list_wrap = QWidget()
        list_lay = QVBoxLayout(list_wrap)
        list_lay.setContentsMargins(0, 4, 18, 0)
        list_lay.setSpacing(8)

        list_title = QLabel("发现")
        list_title.setObjectName("pageTitle")
        list_lay.addWidget(list_title)

        self.overview_findings = QTableWidget(0, 4)
        self.overview_findings.setHorizontalHeaderLabels(["等级", "标题", "分类", "来源"])
        self.overview_findings.verticalHeader().setVisible(False)
        self.overview_findings.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.overview_findings.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.overview_findings.setShowGrid(False)
        self.overview_findings.verticalHeader().setDefaultSectionSize(42)
        self.overview_findings.itemSelectionChanged.connect(self.overview_finding_selected)

        h = self.overview_findings.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(1, QHeaderView.Stretch)
        h.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(3, QHeaderView.Stretch)

        list_lay.addWidget(self.overview_findings, 1)

        pipeline_label = QLabel("资源链路")
        pipeline_label.setObjectName("sectionLabel")
        list_lay.addWidget(pipeline_label)

        self.pipeline = PipelineWidget()
        list_lay.addWidget(self.pipeline)

        body.addWidget(list_wrap)

        # Inspector
        inspector = QWidget()
        inspector.setMinimumWidth(320)
        ins = QVBoxLayout(inspector)
        ins.setContentsMargins(18, 4, 0, 0)
        ins.setSpacing(9)

        inspector_title = QLabel("检查器")
        inspector_title.setObjectName("pageTitle")
        ins.addWidget(inspector_title)
        ins.addWidget(self.line())

        self.overview_inspector = QPlainTextEdit()
        self.overview_inspector.setReadOnly(True)
        self.overview_inspector.setPlaceholderText("选择一条发现查看详情。")
        ins.addWidget(self.overview_inspector, 1)

        body.addWidget(inspector)
        body.setSizes([1000, 380])

        lay.addWidget(body, 1)

    # ------------------------------------------------------------------
    # Scan
    # ------------------------------------------------------------------
    def build_scan_page(self):
        lay = self.page_layout(self.pages["扫描"])
        lay.addWidget(self.section_header("扫描", "网络分析与本地文件分析"))

        split = QSplitter(Qt.Horizontal)
        split.setChildrenCollapsible(False)

        config = QWidget()
        cl = QVBoxLayout(config)
        cl.setContentsMargins(0, 0, 20, 0)
        cl.setSpacing(10)

        network_label = QLabel("网络")
        network_label.setObjectName("sectionLabel")
        cl.addWidget(network_label)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(12)

        self.timeout = StepSpinBox()
        self.timeout.setRange(2, 120)
        self.timeout.setValue(15)

        self.max_scripts = StepSpinBox()
        self.max_scripts.setRange(1, 500)
        self.max_scripts.setValue(50)

        self.proxy = QLineEdit()
        self.proxy.setPlaceholderText("http://127.0.0.1:8080")

        grid.addWidget(QLabel("超时"), 0, 0)
        grid.addWidget(self.timeout, 0, 1)
        grid.addWidget(QLabel("最多 JS"), 0, 2)
        grid.addWidget(self.max_scripts, 0, 3)
        grid.addWidget(QLabel("代理"), 1, 0)
        grid.addWidget(self.proxy, 1, 1, 1, 3)

        cl.addLayout(grid)
        cl.addSpacing(4)

        self.same_origin = QCheckBox("仅分析同源资源")
        self.same_origin.setChecked(True)

        self.derive_map = QCheckBox("尝试同名 .map")
        self.fetch_map_sources = QCheckBox("Map 未内嵌源码时尝试读取 sources")

        self.verify_tls = QCheckBox("验证 TLS 证书")
        self.verify_tls.setChecked(True)

        cl.addWidget(self.same_origin)
        cl.addWidget(self.derive_map)
        cl.addWidget(self.fetch_map_sources)
        cl.addWidget(self.verify_tls)

        cl.addSpacing(12)
        cl.addWidget(self.line())

        local_label = QLabel("本地")
        local_label.setObjectName("sectionLabel")
        cl.addWidget(local_label)

        choose = QPushButton("选择或拖入 JS / Map")
        choose.clicked.connect(self.import_local_files)
        cl.addWidget(choose)

        self.local_label = QLabel("可将 JS、Map、JSON 或 TXT 文件拖入窗口")
        self.local_label.setObjectName("muted")
        self.local_label.setWordWrap(True)
        cl.addWidget(self.local_label)

        local_run = QPushButton("分析本地文件")
        local_run.setObjectName("primary")
        local_run.clicked.connect(self.run_local_scan)
        cl.addWidget(local_run)

        cl.addStretch()
        split.addWidget(config)

        log_wrap = QWidget()
        ll = QVBoxLayout(log_wrap)
        ll.setContentsMargins(20, 0, 0, 0)
        ll.setSpacing(8)

        log_label = QLabel("日志")
        log_label.setObjectName("sectionLabel")
        ll.addWidget(log_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()
        ll.addWidget(self.progress)

        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setPlaceholderText("分析日志")
        ll.addWidget(self.log, 1)

        split.addWidget(log_wrap)
        split.setSizes([480, 920])

        lay.addWidget(split, 1)

    # ------------------------------------------------------------------
    # Resources
    # ------------------------------------------------------------------
    def build_resources_page(self):
        lay = self.page_layout(self.pages["资源"])
        lay.addWidget(self.section_header("资源", "页面、JavaScript、Source Map 与源码资源"))

        split = QSplitter(Qt.Horizontal)
        split.setChildrenCollapsible(False)

        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 18, 0)

        self.resource_table = QTableWidget(0, 5)
        self.resource_table.setHorizontalHeaderLabels(["类型", "位置", "HTTP", "大小", "备注"])
        self.resource_table.verticalHeader().setVisible(False)
        self.resource_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.resource_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.resource_table.setShowGrid(False)
        self.resource_table.verticalHeader().setDefaultSectionSize(40)
        self.resource_table.itemSelectionChanged.connect(self.resource_selected)

        h = self.resource_table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(1, QHeaderView.Stretch)
        h.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(4, QHeaderView.Stretch)

        ll.addWidget(self.resource_table)
        split.addWidget(left)

        inspector = QWidget()
        il = QVBoxLayout(inspector)
        il.setContentsMargins(18, 0, 0, 0)
        il.setSpacing(8)

        lab = QLabel("检查器")
        lab.setObjectName("sectionLabel")
        il.addWidget(lab)

        self.resource_detail = QPlainTextEdit()
        self.resource_detail.setReadOnly(True)
        self.resource_detail.setPlaceholderText("选择资源查看详情。")
        il.addWidget(self.resource_detail, 1)

        split.addWidget(inspector)
        split.setSizes([1030, 350])
        lay.addWidget(split, 1)

    # ------------------------------------------------------------------
    # Findings
    # ------------------------------------------------------------------
    def build_findings_page(self):
        lay = self.page_layout(self.pages["发现"])

        filters = QHBoxLayout()
        filters.setSpacing(8)

        title = QLabel("发现")
        title.setObjectName("pageTitle")
        filters.addWidget(title)
        filters.addStretch()

        self.finding_severity = QComboBox()
        self.finding_severity.addItems(["全部等级", "high", "medium", "low", "info"])

        self.finding_category = QComboBox()
        self.finding_category.addItems(
            ["全部分类", "secret", "pii", "endpoint", "infrastructure", "sourcemap", "debug", "custom"]
        )

        self.finding_search = QLineEdit()
        self.finding_search.setPlaceholderText("搜索")
        self.finding_search.setMaximumWidth(280)

        self.finding_severity.currentTextChanged.connect(self.refresh_findings)
        self.finding_category.currentTextChanged.connect(self.refresh_findings)
        self.finding_search.textChanged.connect(self.refresh_findings)

        filters.addWidget(self.finding_severity)
        filters.addWidget(self.finding_category)
        filters.addWidget(self.finding_search)

        lay.addLayout(filters)
        lay.addWidget(self.line())

        split = QSplitter(Qt.Horizontal)
        split.setChildrenCollapsible(False)

        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 18, 0)

        self.finding_table = QTableWidget(0, 5)
        self.finding_table.setHorizontalHeaderLabels(["等级", "标题", "分类", "来源", "行"])
        self.finding_table.verticalHeader().setVisible(False)
        self.finding_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.finding_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.finding_table.setShowGrid(False)
        self.finding_table.verticalHeader().setDefaultSectionSize(42)
        self.finding_table.itemSelectionChanged.connect(self.finding_selected)

        h = self.finding_table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(1, QHeaderView.Stretch)
        h.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(3, QHeaderView.Stretch)
        h.setSectionResizeMode(4, QHeaderView.ResizeToContents)

        ll.addWidget(self.finding_table)
        split.addWidget(left)

        inspector = QWidget()
        il = QVBoxLayout(inspector)
        il.setContentsMargins(18, 0, 0, 0)
        il.setSpacing(8)

        insp_title = QLabel("检查器")
        insp_title.setObjectName("sectionLabel")
        il.addWidget(insp_title)

        self.finding_detail = QPlainTextEdit()
        self.finding_detail.setReadOnly(True)
        self.finding_detail.setPlaceholderText("选择一条发现查看完整证据。")
        il.addWidget(self.finding_detail, 1)

        split.addWidget(inspector)
        split.setSizes([1030, 350])

        lay.addWidget(split, 1)

    # ------------------------------------------------------------------
    # Sources
    # ------------------------------------------------------------------
    def build_sources_page(self):
        lay = self.page_layout(self.pages["源码"])

        top = QHBoxLayout()
        title = QLabel("源码")
        title.setObjectName("pageTitle")
        top.addWidget(title)
        top.addStretch()

        self.source_search = QLineEdit()
        self.source_search.setPlaceholderText("搜索文件")
        self.source_search.setMaximumWidth(280)
        self.source_search.textChanged.connect(self.refresh_sources)
        top.addWidget(self.source_search)

        export_btn = QPushButton("导出源码")
        export_btn.clicked.connect(self.export_source_files)
        top.addWidget(export_btn)

        lay.addLayout(top)
        lay.addWidget(self.line())

        split = QSplitter(Qt.Horizontal)
        split.setChildrenCollapsible(False)

        self.source_list = QListWidget()
        self.source_list.currentRowChanged.connect(self.source_selected)
        split.addWidget(self.source_list)

        self.source_view = QPlainTextEdit()
        self.source_view.setReadOnly(True)
        self.source_view.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.source_view.setFont(QFont("Consolas", 10))
        split.addWidget(self.source_view)

        split.setSizes([320, 1100])
        lay.addWidget(split, 1)

    # ------------------------------------------------------------------
    # Rules
    # ------------------------------------------------------------------
    def build_rules_page(self):
        lay = self.page_layout(self.pages["规则"])

        add_btn = QPushButton("添加规则")
        add_btn.setObjectName("primary")
        add_btn.clicked.connect(self.add_rule)

        lay.addWidget(self.section_header("规则", "内置规则与自定义 Regex", add_btn))
        lay.addWidget(self.line())

        self.rule_table = QTableWidget(0, 5)
        self.rule_table.setHorizontalHeaderLabels(["来源", "等级", "分类", "名称", "Regex"])
        self.rule_table.verticalHeader().setVisible(False)
        self.rule_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.rule_table.setShowGrid(False)
        self.rule_table.verticalHeader().setDefaultSectionSize(40)

        h = self.rule_table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(3, QHeaderView.Stretch)
        h.setSectionResizeMode(4, QHeaderView.Stretch)

        lay.addWidget(self.rule_table, 1)

    # ------------------------------------------------------------------
    # Project
    # ------------------------------------------------------------------
    def build_project_page(self):
        lay = self.page_layout(self.pages["项目设置"])
        lay.addWidget(self.section_header("项目设置", "项目配置与结果导出"))
        lay.addWidget(self.line())

        grid = QGridLayout()
        grid.setHorizontalSpacing(48)
        grid.setVerticalSpacing(12)

        project_title = QLabel("项目")
        project_title.setObjectName("sectionLabel")
        grid.addWidget(project_title, 0, 0)

        export_title = QLabel("结果")
        export_title.setObjectName("sectionLabel")
        grid.addWidget(export_title, 0, 1)

        save_btn = QPushButton("保存项目")
        save_btn.setObjectName("primary")
        save_btn.clicked.connect(self.save_project_ui)
        grid.addWidget(save_btn, 1, 0)

        open_btn = QPushButton("打开项目")
        open_btn.clicked.connect(self.open_project_ui)
        grid.addWidget(open_btn, 2, 0)

        export_btn = QPushButton("导出报告与 SnowEdge 联动包")
        export_btn.setObjectName("primary")
        export_btn.clicked.connect(self.export_results)
        grid.addWidget(export_btn, 1, 1)

        info = QLabel("完整恢复源码单独在「源码」页面导出。")
        info.setObjectName("muted")
        info.setWordWrap(True)
        grid.addWidget(info, 2, 1)

        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        lay.addLayout(grid)
        lay.addStretch()

    # ------------------------------------------------------------------
    # Scanner / data
    # ------------------------------------------------------------------
    def all_rules(self):
        return builtin_rules() + self.custom_rules

    def start_scan(self):
        target = self.target.text().strip()
        if not target:
            QMessageBox.information(self, "缺少目标", "请输入 http:// 或 https:// 开头的目标 URL。")
            return

        scanner = SnowLensScanner(
            target,
            same_origin_only=self.same_origin.isChecked(),
            derive_map_name=self.derive_map.isChecked(),
            fetch_map_sources=self.fetch_map_sources.isChecked(),
            timeout=self.timeout.value(),
            max_scripts=self.max_scripts.value(),
            verify_tls=self.verify_tls.isChecked(),
            proxy=self.proxy.text().strip() or None,
            rules=self.all_rules(),
        )

        self.log.clear()
        self.progress.show()
        self.top_status.setText("分析中")

        self.thread = QThread()
        self.worker = ScanWorker(scanner)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.log.connect(self.log.appendPlainText)
        self.worker.done.connect(self.scan_done)
        self.worker.failed.connect(self.scan_failed)
        self.worker.done.connect(self.thread.quit)
        self.worker.failed.connect(self.thread.quit)

        self.thread.start()

    def scan_done(self, bundle):
        self.bundle = bundle
        self.progress.hide()
        self.top_status.setText("完成")

        self.log.appendPlainText(
            f"\n完成：资源 {len(bundle.resources)}，源码 {len(bundle.sources)}，发现 {len(bundle.findings)}"
        )

        self.refresh_overview()
        self.refresh_resources()
        self.refresh_findings()
        self.refresh_sources()

    def scan_failed(self, msg):
        self.progress.hide()
        self.top_status.setText("失败")
        QMessageBox.critical(self, "分析失败", msg)

    def import_local_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择 JS / Source Map",
            "",
            "JavaScript / Source Map (*.js *.mjs *.map *.json *.txt);;All Files (*)",
        )
        if files:
            self.local_files = files
            self.local_label.setText(f"{len(files)} 个文件")

    def run_local_scan(self):
        if not self.local_files:
            QMessageBox.information(self, "未选择文件", "请先选择本地 JS 或 .map 文件。")
            return

        try:
            self.bundle = scan_local_files(self.local_files, self.all_rules())
            self.top_status.setText("完成")
            self.refresh_overview()
            self.refresh_resources()
            self.refresh_findings()
            self.refresh_sources()
            self.show_page("发现")
        except Exception as e:
            QMessageBox.critical(self, "本地分析失败", str(e))

    # ------------------------------------------------------------------
    # Overview refresh / inspector
    # ------------------------------------------------------------------
    def refresh_overview(self):
        if not hasattr(self, "overview_metrics"):
            return

        stats = self.bundle.stats or {}
        for key, label in self.overview_metrics.items():
            label.setText(str(stats.get(key, 0)))

        target = self.bundle.target or self.target.text().strip()
        self.overview_target.setText(target if target else "未选择目标")

        if self.bundle.started_at:
            self.overview_meta.setText(
                f"{self.bundle.started_at} · {len(self.bundle.resources)} resources · "
                f"{len(self.bundle.findings)} findings"
            )
        else:
            self.overview_meta.setText("尚未运行分析")

        recent = self.bundle.findings[:12]
        self.overview_findings.setRowCount(len(recent))
        self.overview_findings.setProperty("sourceRows", list(range(len(recent))))

        for row, finding in enumerate(recent):
            vals = [finding.severity, finding.title, finding.category, finding.source]
            for col, val in enumerate(vals):
                item = QTableWidgetItem(str(val))
                if col == 0:
                    item.setForeground(QColor(self.severity_color(finding.severity)))
                self.overview_findings.setItem(row, col, item)

        resource_counts = {}
        for res in self.bundle.resources:
            resource_counts[res.kind] = resource_counts.get(res.kind, 0) + 1

        self.pipeline.set_data(
            self.colors,
            [
                resource_counts.get("page", 0),
                resource_counts.get("script", 0),
                resource_counts.get("source-map", 0),
                len(self.bundle.sources),
                len(self.bundle.findings),
            ],
        )

        if not recent:
            self.overview_inspector.clear()

    def severity_color(self, severity):
        return {
            "high": self.colors["danger"],
            "medium": self.colors["warning"],
            "low": self.colors["success"],
            "info": self.colors["info"],
        }.get(severity, self.colors["muted"])

    def finding_text(self, finding):
        return (
            f"{finding.title}\n\n"
            f"等级        {finding.severity}\n"
            f"分类        {finding.category}\n"
            f"置信度      {finding.confidence}\n"
            f"规则        {finding.rule_id}\n"
            f"来源        {finding.source}\n"
            f"行号        {finding.line}\n"
            f"聚类        {finding.cluster}\n\n"
            f"证据\n{finding.evidence}\n\n"
            f"修复建议\n{finding.recommendation}"
        )

    def overview_finding_selected(self):
        row = self.overview_findings.currentRow()
        if row < 0 or row >= len(self.bundle.findings):
            return
        finding = self.bundle.findings[row]
        self.overview_inspector.setPlainText(self.finding_text(finding))

    # ------------------------------------------------------------------
    # Resources
    # ------------------------------------------------------------------
    def refresh_resources(self):
        if not hasattr(self, "resource_table"):
            return

        rows = self.bundle.resources
        self.resource_table.setRowCount(len(rows))

        for row, res in enumerate(rows):
            vals = [res.kind, res.location, res.status, res.size, res.notes]
            for col, val in enumerate(vals):
                self.resource_table.setItem(row, col, QTableWidgetItem(str(val)))

        if not rows:
            self.resource_detail.clear()

    def resource_selected(self):
        row = self.resource_table.currentRow()
        if row < 0 or row >= len(self.bundle.resources):
            return

        res = self.bundle.resources[row]
        self.resource_detail.setPlainText(
            f"{res.location}\n\n"
            f"类型          {res.kind}\n"
            f"HTTP          {res.status}\n"
            f"Content-Type  {res.content_type}\n"
            f"大小          {res.size}\n"
            f"SHA256        {res.sha256}\n"
            f"父资源        {res.parent}\n\n"
            f"备注\n{res.notes}"
        )

    # ------------------------------------------------------------------
    # Findings
    # ------------------------------------------------------------------
    def filtered_findings(self):
        severity = self.finding_severity.currentText()
        category = self.finding_category.currentText()
        query = self.finding_search.text().strip().lower()

        out = []
        for idx, finding in enumerate(self.bundle.findings):
            if severity != "全部等级" and finding.severity != severity:
                continue
            if category != "全部分类" and finding.category != category:
                continue

            hay = " ".join(
                [finding.title, finding.source, finding.evidence, finding.rule_id]
            ).lower()

            if query and query not in hay:
                continue

            out.append((idx, finding))
        return out

    def refresh_findings(self, *args):
        if not hasattr(self, "finding_table"):
            return

        rows = self.filtered_findings()
        self.finding_table.setRowCount(len(rows))
        self.finding_table.setProperty("sourceRows", [idx for idx, _ in rows])

        for row, (idx, finding) in enumerate(rows):
            vals = [
                finding.severity,
                finding.title,
                finding.category,
                finding.source,
                finding.line,
            ]
            for col, val in enumerate(vals):
                item = QTableWidgetItem(str(val))
                if col == 0:
                    item.setForeground(QColor(self.severity_color(finding.severity)))
                self.finding_table.setItem(row, col, item)

    def finding_selected(self):
        row = self.finding_table.currentRow()
        if row < 0:
            return

        source_rows = self.finding_table.property("sourceRows") or []
        if row >= len(source_rows):
            return

        finding = self.bundle.findings[source_rows[row]]
        self.finding_detail.setPlainText(self.finding_text(finding))

    # ------------------------------------------------------------------
    # Sources
    # ------------------------------------------------------------------
    def refresh_sources(self, *args):
        if not hasattr(self, "source_list"):
            return

        query = self.source_search.text().strip().lower()
        self.source_list.clear()

        source_rows = []
        for idx, source in enumerate(self.bundle.sources):
            if query and query not in source.path.lower():
                continue
            self.source_list.addItem(QListWidgetItem(source.path))
            source_rows.append(idx)

        self.source_list.setProperty("sourceRows", source_rows)

        if self.source_list.count():
            self.source_list.setCurrentRow(0)
        else:
            self.source_view.clear()

    def source_selected(self, row):
        if row < 0:
            return

        source_rows = self.source_list.property("sourceRows") or []
        if row >= len(source_rows):
            return

        source = self.bundle.sources[source_rows[row]]
        self.source_view.setPlainText(source.content)

    # ------------------------------------------------------------------
    # Rules
    # ------------------------------------------------------------------
    def refresh_rules(self):
        if not hasattr(self, "rule_table"):
            return

        rules = [(False, r) for r in builtin_rules()] + [(True, r) for r in self.custom_rules]
        self.rule_table.setRowCount(len(rules))

        for row, (custom, rule) in enumerate(rules):
            vals = [
                "自定义" if custom else "内置",
                rule.severity,
                rule.category,
                rule.name,
                rule.regex,
            ]
            for col, val in enumerate(vals):
                item = QTableWidgetItem(str(val))
                if col == 1:
                    item.setForeground(QColor(self.severity_color(rule.severity)))
                self.rule_table.setItem(row, col, item)

    def add_rule(self):
        dialog = RuleDialog(self)
        if dialog.exec() != QDialog.Accepted:
            return

        regex = dialog.regex.toPlainText().strip()
        if not regex:
            return

        import re
        try:
            re.compile(regex)
        except Exception as e:
            QMessageBox.critical(self, "Regex 无效", str(e))
            return

        self.custom_rules.append(
            Rule(
                rule_id=dialog.rule_id.text().strip() or "custom.rule",
                name=dialog.name.text().strip() or "Custom pattern",
                category=dialog.category.currentText(),
                severity=dialog.severity.currentText(),
                regex=regex,
                recommendation=dialog.recommendation.text().strip() or "Review manually.",
                mask=dialog.mask.isChecked(),
            )
        )
        self.refresh_rules()

    # ------------------------------------------------------------------
    # Export / Project
    # ------------------------------------------------------------------
    def export_source_files(self):
        if not self.bundle.sources:
            QMessageBox.information(self, "没有源码", "当前没有恢复出的 sourcesContent。")
            return

        folder = QFileDialog.getExistingDirectory(self, "选择源码导出目录")
        if not folder:
            return

        export_sources(self.bundle, folder)
        QMessageBox.information(self, "导出完成", f"已导出 {len(self.bundle.sources)} 个源码文件。")

    def export_results(self):
        if not self.bundle.findings and not self.bundle.resources:
            QMessageBox.information(self, "没有结果", "请先执行一次分析。")
            return

        folder = QFileDialog.getExistingDirectory(self, "选择报告目录")
        if not folder:
            return

        base = Path(folder) / "snowlens-results"
        export_json(self.bundle, str(base) + ".json")
        export_csv(self.bundle, str(base) + ".csv")
        export_html(self.bundle, str(base) + ".html")
        export_snowedge(self.bundle, str(base) + ".snowedge.json")

        QMessageBox.information(
            self,
            "导出完成",
            f"{base}.json\n{base}.csv\n{base}.html\n{base}.snowedge.json"
        )

    def project_config(self):
        return {
            "target": self.target.text(),
            "same_origin_only": self.same_origin.isChecked(),
            "derive_map_name": self.derive_map.isChecked(),
            "fetch_map_sources": self.fetch_map_sources.isChecked(),
            "verify_tls": self.verify_tls.isChecked(),
            "timeout": self.timeout.value(),
            "max_scripts": self.max_scripts.value(),
            "proxy": self.proxy.text(),
            "theme": self.theme,
            "ui_scale": self.ui_scale,
        }

    def save_project_ui(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "保存项目", "", "SnowLens Project (*.snowlens)"
        )
        if not path:
            return

        if not path.endswith(".snowlens"):
            path += ".snowlens"

        save_project(path, self.project_config(), self.custom_rules, self.bundle)

    def open_project_ui(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "打开项目", "", "SnowLens Project (*.snowlens *.lsproj);;All Files (*)"
        )
        if not path:
            return

        try:
            cfg, rules, bundle = load_project(path)

            self.custom_rules = rules
            self.bundle = bundle
            self.target.setText(cfg.get("target", ""))
            self.same_origin.setChecked(cfg.get("same_origin_only", True))
            self.derive_map.setChecked(cfg.get("derive_map_name", False))
            self.fetch_map_sources.setChecked(cfg.get("fetch_map_sources", False))
            self.verify_tls.setChecked(cfg.get("verify_tls", True))
            self.timeout.setValue(int(cfg.get("timeout", 15)))
            self.max_scripts.setValue(int(cfg.get("max_scripts", 50)))
            self.proxy.setText(cfg.get("proxy", ""))

            loaded_theme = cfg.get("theme")
            if loaded_theme in ("light", "dark") and loaded_theme != self.theme:
                self.theme = loaded_theme
                self.colors = DARK if self.theme == "dark" else LIGHT
                self.apply_theme()
                self.theme_btn.setText("浅色" if self.theme == "dark" else "深色")

            loaded_scale = cfg.get("ui_scale")
            if loaded_scale in (0.9, 1.0, 1.1, 1.2, 1.3):
                self.scale_combo.setCurrentText(f"{int(loaded_scale * 100)}%")

            self.refresh_rules()
            self.refresh_overview()
            self.refresh_resources()
            self.refresh_findings()
            self.refresh_sources()
            self.top_status.setText("项目已恢复")
        except Exception as e:
            QMessageBox.critical(self, "打开项目失败", str(e))

    def dragEnterEvent(self, event):
        urls = event.mimeData().urls() if event.mimeData().hasUrls() else []
        allowed = {".js", ".mjs", ".map", ".json", ".txt"}
        if any(url.isLocalFile() and Path(url.toLocalFile()).suffix.lower() in allowed for url in urls):
            event.acceptProposedAction()

    def dropEvent(self, event):
        allowed = {".js", ".mjs", ".map", ".json", ".txt"}
        files = [
            url.toLocalFile()
            for url in event.mimeData().urls()
            if url.isLocalFile() and Path(url.toLocalFile()).suffix.lower() in allowed
        ]
        if not files:
            return
        self.local_files = files
        self.local_label.setText(f"已拖入 {len(files)} 个文件")
        self.show_page("扫描")
        self.top_status.setText("文件已就绪")
        event.acceptProposedAction()


def _write_crash_log(exc_type, exc_value, exc_tb):
    try:
        path = Path(__file__).with_name("snowlens_crash.log")
        path.write_text(
            "".join(traceback.format_exception(exc_type, exc_value, exc_tb)),
            encoding="utf-8",
        )
        return path
    except Exception:
        return None


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("SnowLens")
    app.setApplicationVersion(PRODUCT_VERSION)
    app.setWindowIcon(QIcon(str(resource_path("assets/snowlens-icon.ico"))))
    app.setStyle("Fusion")

    def exception_hook(exc_type, exc_value, exc_tb):
        log_path = _write_crash_log(exc_type, exc_value, exc_tb)
        detail = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        QMessageBox.critical(
            None,
            "SnowLens 运行错误",
            (f"错误日志：{log_path}\n\n" if log_path else "")
            + detail[-3500:]
        )
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = exception_hook

    try:
        win = App()
        win.showMaximized()
        return app.exec()
    except Exception:
        exc_type, exc_value, exc_tb = sys.exc_info()
        log_path = _write_crash_log(exc_type, exc_value, exc_tb)
        detail = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))

        QMessageBox.critical(
            None,
            "SnowLens 启动失败",
            (f"错误日志：{log_path}\n\n" if log_path else "")
            + detail[-3500:]
        )
        print(detail, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
