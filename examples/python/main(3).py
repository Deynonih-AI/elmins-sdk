
import sys
import ctypes
import math
import time
import html
from pathlib import Path
from typing import Any

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QComboBox,
    QScrollArea,
    QFrame,
    QLayout,
    QSizePolicy,
    QMessageBox,
    QTextEdit,
)
from PySide6.QtCore import QTimer, Qt, QPointF
from PySide6.QtGui import QPainter, QPen, QFont, QPainterPath, QColor, QLinearGradient


# ==================================================
# Project paths
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
DLL_PATH = BASE_DIR / "dll" / "CCDUSBDCOM01.DLL"


# ==================================================
# Parameter IDs
# ==================================================

PRM_DIGIT = 1
PRM_PIXELRATE = 2
PRM_READOUTS = 4
PRM_EXPTIME = 5
PRM_SYNCHR = 6
PRM_NUMPIXELSH = 7
PRM_NUMPIXELSV = 8


# ==================================================
# Synchronization modes
# Display text -> DLL value
# ==================================================

SYNC_MODES = [
    ("No synchronization", 0x01),
    ("Control — first accumulation", 0x20),
    ("Control — every frame", 0x04),
    ("Control — negative pulse", 0x08),
    ("External — first frame", 0x10),
    ("External — every frame", 0x02),
]

SYNC_NAMES = {
    value: name for name, value in SYNC_MODES
}


# ==================================================
# Signal plot widget
# ==================================================

class SignalPlotWidget(QWidget):
    """Dependency-free signal plot with mouse zoom and pan."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []
        self.x_view = None
        self.y_view = None
        self._plot_bounds = None
        self._drag_start = None
        self._drag_view = None
        self.setMinimumHeight(200)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        self.setStyleSheet("background-color: #111E2A;")
        self.setToolTip(
            "Mouse wheel: zoom X and Y | Ctrl + wheel: zoom X | "
            "Shift + wheel: zoom Y | Left-drag: pan | Double-click: reset"
        )

    def set_data(self, values):
        self.data = list(values) if values is not None else []
        self.reset_zoom()

    def reset_zoom(self):
        self.x_view = None
        self.y_view = None
        self._drag_start = None
        self._drag_view = None
        self.update()

    def _auto_ranges(self):
        count = len(self.data)
        x_min, x_max = 0.0, float(max(count - 1, 1))
        if not self.data:
            return (x_min, x_max), (0.0, 1.0)
        minimum = min(self.data)
        maximum = max(self.data)
        if minimum == maximum:
            padding = max(abs(float(minimum)) * 0.05, 1.0)
        else:
            padding = (maximum - minimum) * 0.06
        return (x_min, x_max), (float(minimum) - padding, float(maximum) + padding)

    def _current_ranges(self):
        auto_x, auto_y = self._auto_ranges()
        return self.x_view or auto_x, self.y_view or auto_y

    def wheelEvent(self, event):
        if not self.data or self._plot_bounds is None:
            event.ignore()
            return
        delta = event.angleDelta().y()
        if not delta:
            event.ignore()
            return

        factor = 0.80 if delta > 0 else 1.25
        x_range, y_range = self._current_ranges()
        bounds = self._plot_bounds
        px = min(max(event.position().x(), bounds[0]), bounds[1])
        py = min(max(event.position().y(), bounds[2]), bounds[3])
        x_fraction = (px - bounds[0]) / max(bounds[1] - bounds[0], 1.0)
        y_fraction = (bounds[3] - py) / max(bounds[3] - bounds[2], 1.0)
        modifiers = event.modifiers()

        if not (modifiers & Qt.KeyboardModifier.ShiftModifier):
            anchor_x = x_range[0] + x_fraction * (x_range[1] - x_range[0])
            new_width = max((x_range[1] - x_range[0]) * factor, 1.0)
            self.x_view = (
                anchor_x - x_fraction * new_width,
                anchor_x + (1.0 - x_fraction) * new_width,
            )
        if not (modifiers & Qt.KeyboardModifier.ControlModifier):
            anchor_y = y_range[0] + y_fraction * (y_range[1] - y_range[0])
            new_height = max((y_range[1] - y_range[0]) * factor, 1.0)
            self.y_view = (
                anchor_y - y_fraction * new_height,
                anchor_y + (1.0 - y_fraction) * new_height,
            )
        self.update()
        event.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._plot_bounds:
            x0, x1, y0, y1 = self._plot_bounds
            pos = event.position()
            if x0 <= pos.x() <= x1 and y0 <= pos.y() <= y1:
                self._drag_start = pos
                self._drag_view = self._current_ranges()
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_start is not None and self._drag_view is not None:
            x0, x1, y0, y1 = self._plot_bounds
            width = max(x1 - x0, 1.0)
            height = max(y1 - y0, 1.0)
            dx = event.position().x() - self._drag_start.x()
            dy = event.position().y() - self._drag_start.y()
            old_x, old_y = self._drag_view
            x_shift = -dx / width * (old_x[1] - old_x[0])
            y_shift = dy / height * (old_y[1] - old_y[0])
            self.x_view = (old_x[0] + x_shift, old_x[1] + x_shift)
            self.y_view = (old_y[0] + y_shift, old_y[1] + y_shift)
            self.update()
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._drag_start is not None:
            self._drag_start = None
            self._drag_view = None
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.reset_zoom()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.fillRect(self.rect(), QColor("#0D1B28"))

        area = self.rect().adjusted(68, 22, -18, -48)
        painter.setPen(QPen(QColor("#294457"), 1))
        painter.setBrush(QColor("#091521"))
        painter.drawRoundedRect(area, 8, 8)

        if not self.data:
            self._plot_bounds = None
            painter.setPen(QColor("#8299A9"))
            painter.setFont(QFont("Segoe UI", 11))
            painter.drawText(area, Qt.AlignmentFlag.AlignCenter, "No frame acquired")
            painter.end()
            return

        x_range, y_range = self._current_ranges()
        x_min, x_max = x_range
        y_min, y_max = y_range
        if x_max <= x_min:
            x_max = x_min + 1.0
        if y_max <= y_min:
            y_max = y_min + 1.0

        left, right = float(area.left() + 10), float(area.right() - 10)
        top, bottom = float(area.top() + 10), float(area.bottom() - 10)
        plot_width = max(right - left, 1.0)
        plot_height = max(bottom - top, 1.0)
        self._plot_bounds = (left, right, top, bottom)

        painter.setFont(QFont("Segoe UI", 8))
        for index in range(5):
            fraction = index / 4.0
            y = bottom - fraction * plot_height
            value = y_min + fraction * (y_max - y_min)
            painter.setPen(QPen(QColor("#203747"), 1, Qt.PenStyle.DotLine))
            painter.drawLine(int(left), int(y), int(right), int(y))
            painter.setPen(QColor("#8DA5B4"))
            painter.drawText(2, int(y - 8), 58, 16,
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                             f"{value:.0f}")

            x_value = x_min + fraction * (x_max - x_min)
            x = left + fraction * plot_width
            painter.setPen(QPen(QColor("#203747"), 1, Qt.PenStyle.DotLine))
            painter.drawLine(int(x), int(top), int(x), int(bottom))
            painter.setPen(QColor("#8DA5B4"))
            painter.drawText(int(x - 38), int(bottom + 5), 76, 16,
                             Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter,
                             f"{x_value:,.0f}")

        painter.setPen(QColor("#AFC2CE"))
        painter.drawText(area.adjusted(0, 0, 0, 0),
                         Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter,
                         "PIXEL INDEX")

        path = QPainterPath()
        count = len(self.data)
        started = False
        for index, value in enumerate(self.data):
            if index < x_min or index > x_max:
                continue
            x = left + ((index - x_min) / (x_max - x_min)) * plot_width
            y = bottom - ((float(value) - y_min) / (y_max - y_min)) * plot_height
            point = QPointF(x, y)
            if not started:
                path.moveTo(point)
                started = True
            else:
                path.lineTo(point)

        fill_path = QPainterPath(path)
        if started:
            fill_path.lineTo(QPointF(right, bottom))
            fill_path.lineTo(QPointF(left, bottom))
            fill_path.closeSubpath()
            painter.save()
            painter.setClipRect(area.adjusted(1, 1, -1, -1))
            gradient = QLinearGradient(0, top, 0, bottom)
            gradient.setColorAt(0.0, QColor(36, 220, 197, 58))
            gradient.setColorAt(1.0, QColor(36, 220, 197, 0))
            painter.fillPath(fill_path, gradient)
            painter.setPen(QPen(QColor("#45E2C8"), 1.8))
            painter.drawPath(path)
            painter.restore()

        painter.setPen(QColor("#D8E7ED"))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        painter.drawText(70, 16,
                         f"{count:,} SAMPLES     MIN {min(self.data):,}     MAX {max(self.data):,}")
        painter.end()


class SignalHistogramWidget(QWidget):
    """Square, automatically scaled histogram of the most recently acquired frame."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []
        self.bins = []
        self.minimum = 0
        self.maximum = 1
        self.max_frequency = 1
        self.setFixedSize(200, 200)
        self.setToolTip(
            "Signal value distribution from the latest measurement. "
            "Both axes are scaled automatically."
        )

    def set_data(self, values):
        self.data = [int(value) for value in values] if values is not None else []
        self._build_histogram()
        self.update()

    def _build_histogram(self):
        if not self.data:
            self.bins = []
            self.minimum, self.maximum, self.max_frequency = 0, 1, 1
            return

        self.minimum = min(self.data)
        self.maximum = max(self.data)
        # Use exact-value bins for small ranges; otherwise use 64 evenly
        # spaced bins so the histogram remains readable for high-bit-depth data.
        value_range = self.maximum - self.minimum + 1
        bin_count = min(64, value_range)
        counts = [0] * bin_count

        if value_range <= 64:
            for value in self.data:
                counts[value - self.minimum] += 1
        else:
            scale = bin_count / max(value_range, 1)
            for value in self.data:
                index = min(int((value - self.minimum) * scale), bin_count - 1)
                counts[index] += 1

        self.bins = counts
        self.max_frequency = max(counts) if counts else 1

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.fillRect(self.rect(), QColor("#0D1B28"))

        area = self.rect().adjusted(38, 12, -10, -34)
        painter.setPen(QPen(QColor("#294457"), 1))
        painter.setBrush(QColor("#091521"))
        painter.drawRoundedRect(area, 6, 6)

        if not self.bins:
            painter.setPen(QColor("#8299A9"))
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(area, Qt.AlignmentFlag.AlignCenter, "No data")
            painter.end()
            return

        left = float(area.left() + 5)
        right = float(area.right() - 5)
        top = float(area.top() + 5)
        bottom = float(area.bottom() - 5)
        width = max(right - left, 1.0)
        height = max(bottom - top, 1.0)

        painter.setFont(QFont("Segoe UI", 7))
        for fraction in range(5):
            ratio = fraction / 4.0
            y = bottom - ratio * height
            frequency = self.max_frequency * ratio
            painter.setPen(QPen(QColor("#203747"), 1, Qt.PenStyle.DotLine))
            painter.drawLine(int(left), int(y), int(right), int(y))
            painter.setPen(QColor("#8DA5B4"))
            painter.drawText(1, int(y - 7), 33, 14,
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                             f"{frequency:.0f}")

        count = len(self.bins)
        bar_width = width / count
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#45CDB8"))
        for index, frequency in enumerate(self.bins):
            if frequency <= 0:
                continue
            bar_height = (frequency / self.max_frequency) * height
            x = left + index * bar_width
            y = bottom - bar_height
            painter.drawRect(
                int(x + 0.5),
                int(y),
                max(1, int(bar_width - 1)),
                max(1, int(bar_height)),
            )

        painter.setPen(QColor("#AFC2CE"))
        painter.setFont(QFont("Segoe UI", 7))
        painter.drawText(0, 0, self.width(), 12,
                         Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter,
                         "FREQUENCY")
        painter.drawText(0, self.height() - 20, self.width(), 12,
                         Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter,
                         "SIGNAL VALUE")
        painter.drawText(int(left - 2), int(bottom + 3), 38, 12,
                         Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                         f"{self.minimum:,}")
        painter.drawText(int(right - 40), int(bottom + 3), 40, 12,
                         Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                         f"{self.maximum:,}")
        painter.end()


# ==================================================
# Main window
# ==================================================

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "SensorBridge SDK — Python DLL Integration Example"
        )
        self.resize(760, 850)

        # Explicit type annotation: without it the type checker infers
        # "None" here and reports every self.dll.CCD_* attribute access
        # as "is not a known attribute of None". The handle is a dynamic
        # ctypes.WinDLL object, so Any is the accurate annotation.
        self.dll: Any = None
        self.device_id = 0
        self.device_available = False

        # Acquisition state. The ctypes buffer must remain alive while
        # the DLL may still be writing measurement data into it.
        self.acquisition_buffer = None
        self.acquisition_buffer_size = 0  # capacity in uint32 samples
        self.last_frame_data = None
        self.acquisition_active = False
        self.acquisition_faulted = False
        self.measure_started_at = 0.0

        # Software multiple-acquisition sequence state.
        self.sequence_target = 0
        self.sequence_completed = 0
        self.sequence_sample_count = 0

        self.init_ui()

        self.measure_timer = QTimer(self)
        self.measure_timer.setInterval(20)
        self.measure_timer.timeout.connect(self.poll_measurement_status)

        self.initialize_dll()

    # --------------------------------------------------
    # User interface
    # --------------------------------------------------

    def init_ui(self):

        self.setMinimumSize(900, 560)
        self.resize(1280, 720)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.setCentralWidget(self.scroll_area)

        central_widget = QWidget()
        root = QVBoxLayout(central_widget)
        root.setContentsMargins(8, 6, 8, 6)
        root.setSpacing(6)
        self.scroll_area.setWidget(central_widget)

        # --------------------------------------------------
        # Top header: product + sensor identity + connection
        # Single row. Value font is reduced so both identity
        # fields fit alongside the brand, status and buttons.
        # --------------------------------------------------
        header = QFrame()
        header.setObjectName("topHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 5, 10, 5)
        header_layout.setSpacing(6)

        brand_mark = QLabel("◢")
        brand_mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_mark.setFixedSize(40, 40)
        brand_mark.setStyleSheet(
            "font-size: 32px; font-weight: 800; color: #28D7F2; background: transparent;"
        )
        header_layout.addWidget(brand_mark)

        brand_column = QVBoxLayout()
        brand_column.setSpacing(1)
        title = QLabel("SensorBridge SDK")
        title.setStyleSheet("font-size: 15px; font-weight: 750; color: #EDF5FF; background: transparent;")
        subtitle = QLabel("PYTHON DLL INTEGRATION EXAMPLE")
        subtitle.setStyleSheet("font-size: 6px; letter-spacing: 0.2px; color: #9EB5CE; background: transparent;")
        brand_column.addWidget(title)
        brand_column.addWidget(subtitle)
        header_layout.addLayout(brand_column)
        header_layout.addSpacing(8)

        def add_header_info(caption_text, value_widget, min_width=120, stretch=1):
            separator = QFrame()
            separator.setFrameShape(QFrame.Shape.VLine)
            separator.setStyleSheet("color: #40546D; background: #40546D; max-width: 1px;")
            header_layout.addWidget(separator)
            column = QVBoxLayout()
            column.setSpacing(1)
            caption = QLabel(caption_text)
            caption.setStyleSheet("font-size: 9px; color: #AFC1D7; background: transparent;")
            value_widget.setStyleSheet("font-size: 11px; font-weight: 650; color: #EAF2FF; background: transparent;")
            # Allow the value to expand so long names are not elided.
            value_widget.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Preferred,
            )
            column.addWidget(caption)
            column.addWidget(value_widget)
            container = QWidget()
            container.setLayout(column)
            container.setMinimumWidth(min_width)
            container.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Preferred,
            )
            header_layout.addWidget(container, stretch)

        self.sensor_name_label = QLabel("Detecting sensor…")
        add_header_info("SENSOR MODEL", self.sensor_name_label, 250, stretch=3)
        self.serial_number_label = QLabel("—")
        add_header_info("SERIAL NUMBER", self.serial_number_label, 150, stretch=2)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setStyleSheet("color: #40546D; background: #40546D; max-width: 1px;")
        header_layout.addWidget(separator)
        self.connection_state_label = QLabel("●  INITIALIZING")
        self.connection_state_label.setStyleSheet(self.connection_style(False))
        header_layout.addWidget(self.connection_state_label)
        header_layout.addStretch(1)

        self.settings_button = QPushButton("⚙  Settings")
        self.settings_button.setToolTip("Show or hide acquisition parameters")
        self.settings_button.setStyleSheet(self.secondary_button_style())
        self.settings_button.clicked.connect(self.scroll_to_settings)
        self.about_button = QPushButton("ⓘ  About")
        self.about_button.setStyleSheet(self.secondary_button_style())
        self.about_button.clicked.connect(self.show_about)
        header_layout.addWidget(self.settings_button)
        header_layout.addWidget(self.about_button)
        root.addWidget(header)

        # --------------------------------------------------
        # Main workspace: left controls + large plot area
        # --------------------------------------------------
        workspace = QHBoxLayout()
        workspace.setSpacing(7)

        left_column = QVBoxLayout()
        left_column.setSpacing(6)
        left_column.setContentsMargins(0, 0, 0, 0)

        # Acquisition parameters panel
        self.settings_card = QFrame()
        self.settings_card.setObjectName("panelCard")
        self.settings_card.setFixedWidth(252)
        settings_layout = QVBoxLayout(self.settings_card)
        settings_layout.setContentsMargins(9, 6, 9, 7)
        settings_layout.setSpacing(4)
        settings_title = QLabel("☷  Acquisition Parameters")
        settings_title.setStyleSheet(self.section_style())
        settings_layout.addWidget(settings_title)

        def add_parameter_row(caption_text, widget):
            row = QHBoxLayout()
            row.setSpacing(5)
            caption = QLabel(caption_text)
            caption.setStyleSheet("font-size: 10px; color: #D8E4F2; background: transparent;")
            caption.setMinimumWidth(100)
            row.addWidget(caption)
            row.addWidget(widget, 1)
            settings_layout.addLayout(row)

        self.exposure_edit = QLineEdit("50")
        self.exposure_edit.setPlaceholderText("ms")
        self.exposure_edit.setMaximumWidth(112)
        self.exposure_edit.setStyleSheet(self.input_style())
        add_parameter_row("Exposure Time, ms", self.exposure_edit)

        self.readouts_edit = QLineEdit()
        self.readouts_edit.setPlaceholderText("Readouts")
        self.readouts_edit.setMaximumWidth(112)
        self.readouts_edit.setStyleSheet(self.input_style())
        add_parameter_row("Readouts", self.readouts_edit)

        self.sync_combo = QComboBox()
        for name, value in SYNC_MODES:
            self.sync_combo.addItem(name, value)
        self.sync_combo.setEnabled(False)
        self.sync_combo.setStyleSheet(self.combo_style())
        add_parameter_row("Synchronization", self.sync_combo)

        self.set_exposure_button = QPushButton("✓  Apply Exposure")
        self.set_exposure_button.setEnabled(False)
        self.set_exposure_button.setStyleSheet(self.button_style())
        self.set_exposure_button.clicked.connect(self.set_exposure_time)
        settings_layout.addWidget(self.set_exposure_button)

        self.set_readouts_button = QPushButton("✓  Apply Readouts")
        self.set_readouts_button.setEnabled(False)
        self.set_readouts_button.setStyleSheet(self.button_style())
        self.set_readouts_button.clicked.connect(self.set_readouts)
        settings_layout.addWidget(self.set_readouts_button)

        self.set_sync_button = QPushButton("✓  Apply Synchronization")
        self.set_sync_button.setEnabled(False)
        self.set_sync_button.setStyleSheet(self.button_style())
        self.set_sync_button.clicked.connect(self.set_synchronization)
        settings_layout.addWidget(self.set_sync_button)

        left_column.addWidget(self.settings_card)

        # Acquisition controls panel
        acquisition_card = QFrame()
        acquisition_card.setObjectName("panelCard")
        acquisition_card.setFixedWidth(252)
        acquisition_layout = QVBoxLayout(acquisition_card)
        acquisition_layout.setContentsMargins(9, 6, 9, 7)
        acquisition_layout.setSpacing(4)
        acquisition_title = QLabel("▶  Acquisition Control")
        acquisition_title.setStyleSheet(self.section_style())
        acquisition_layout.addWidget(acquisition_title)

        self.acquire_button = QPushButton("▶  Single Measurement")
        self.acquire_button.setEnabled(False)
        self.acquire_button.setStyleSheet(self.primary_button_style())
        self.acquire_button.clicked.connect(self.start_acquisition)
        acquisition_layout.addWidget(self.acquire_button)

        self.measurement_count_edit = QLineEdit("10")
        self.measurement_count_edit.setPlaceholderText("Number of measurements")
        self.measurement_count_edit.setStyleSheet(self.input_style())
        acquisition_layout.addWidget(self.measurement_count_edit)

        self.start_multiple_button = QPushButton("⟳  Start Acquisition")
        self.start_multiple_button.setEnabled(False)
        self.start_multiple_button.setStyleSheet(self.green_button_style())
        self.start_multiple_button.clicked.connect(self.start_multiple_acquisition)
        acquisition_layout.addWidget(self.start_multiple_button)

        left_column.addWidget(acquisition_card)
        left_column.addStretch(1)
        workspace.addLayout(left_column, 0)

        # Right side: metric cards + plot
        right_column = QVBoxLayout()
        right_column.setSpacing(6)
        metrics_row = QHBoxLayout()
        metrics_row.setSpacing(5)

        def make_metric(caption_text, initial_value):
            card = QFrame()
            card.setObjectName("metricCard")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(8, 5, 8, 5)
            card_layout.setSpacing(1)
            caption = QLabel(caption_text)
            caption.setStyleSheet("font-size: 9px; color: #AFC1D7; background: transparent;")
            value = QLabel(initial_value)
            value.setStyleSheet("font-size: 16px; font-weight: 750; color: #DDEAFF; background: transparent;")
            card_layout.addWidget(caption)
            card_layout.addWidget(value)
            metrics_row.addWidget(card, 1)
            return value

        self.metric_exposure_label = make_metric("EXPOSURE TIME", "— ms")
        self.metric_frame_label = make_metric("FRAME", "000000")
        self.metric_max_label = make_metric("MAX SIGNAL", "—")
        self.metric_mean_label = make_metric("MEAN SIGNAL", "—")
        self.metric_min_label = make_metric("MIN SIGNAL", "—")
        right_column.addLayout(metrics_row)

        plot_card = QFrame()
        plot_card.setObjectName("plotCard")
        plot_layout = QVBoxLayout(plot_card)
        plot_layout.setContentsMargins(8, 5, 8, 5)
        plot_layout.setSpacing(3)
        plot_header = QHBoxLayout()
        plot_title = QLabel("∿  Live Signal")
        plot_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #E8F2FF; background: transparent;")
        plot_header.addWidget(plot_title)
        plot_header.addStretch(1)

        # The plot widget must exist before it is referenced by the button
        # signal, otherwise AttributeError is raised during init_ui().
        self.plot_widget = SignalPlotWidget()
        self.plot_widget.setMinimumHeight(250)
        self.plot_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.reset_zoom_button = QPushButton("⌕  Reset Zoom")
        self.reset_zoom_button.setStyleSheet(self.secondary_button_style())
        self.reset_zoom_button.clicked.connect(self.plot_widget.reset_zoom)
        plot_header.addWidget(self.reset_zoom_button)
        plot_layout.addLayout(plot_header)

        plot_layout.addWidget(self.plot_widget, 1)
        right_column.addWidget(plot_card, 1)
        workspace.addLayout(right_column, 1)
        root.addLayout(workspace, 1)

        # Footer status strip
        footer = QFrame()
        footer.setObjectName("footerBar")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(10, 5, 10, 5)
        self.footer_status_label = QLabel("●  Ready for acquisition")
        self.footer_status_label.setStyleSheet("font-size: 11px; color: #BFECDD; background: transparent;")
        self.footer_last_label = QLabel("Last acquisition: —")
        self.footer_time_label = QLabel("Acquisition time: —")
        for label in (self.footer_last_label, self.footer_time_label):
            label.setStyleSheet("font-size: 11px; color: #B7C7D8; background: transparent;")
        footer_layout.addWidget(self.footer_status_label, 1)
        footer_sep1 = QFrame()
        footer_sep1.setFrameShape(QFrame.Shape.VLine)
        footer_sep1.setStyleSheet("color: #40546D; background: #40546D; max-width: 1px;")
        footer_sep2 = QFrame()
        footer_sep2.setFrameShape(QFrame.Shape.VLine)
        footer_sep2.setStyleSheet("color: #40546D; background: #40546D; max-width: 1px;")
        footer_layout.addWidget(footer_sep1)
        footer_layout.addWidget(self.footer_last_label, 1)
        footer_layout.addWidget(footer_sep2)
        footer_layout.addWidget(self.footer_time_label, 1)
        root.addWidget(footer)

        # Unified event log: initialization, parameter changes and measurements.
        log_card = QFrame()
        log_card.setObjectName("logCard")
        log_layout = QVBoxLayout(log_card)
        log_layout.setContentsMargins(8, 6, 8, 6)
        log_layout.setSpacing(4)
        log_title = QLabel("▤  Event Log")
        log_title.setStyleSheet(self.section_style())
        log_layout.addWidget(log_title)
        self.event_log = QTextEdit()
        self.event_log.setReadOnly(True)
        self.event_log.setMinimumHeight(125)
        self.event_log.setMaximumHeight(175)
        self.event_log.setPlaceholderText("Camera initialization and measurement messages will appear here…")
        self.event_log.setStyleSheet(
            "QTextEdit { background-color: #101820; color: #F2F6FC; "
            "border: 1px solid #40566B; border-radius: 6px; padding: 8px; "
            "font-family: Consolas; font-size: 9pt; selection-background-color: #315A7D; "
            "selection-color: #FFFFFF; } "
            "QScrollBar:vertical { background: #17232E; width: 12px; margin: 2px; } "
            "QScrollBar::handle:vertical { background: #526B80; min-height: 24px; border-radius: 5px; } "
            "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }"
        )
        log_layout.addWidget(self.event_log)
        log_card.setMinimumHeight(220)

        # Square signal-value histogram, aligned to the right of the event log.
        histogram_card = QFrame()
        histogram_card.setObjectName("plotCard")
        histogram_layout = QVBoxLayout(histogram_card)
        histogram_layout.setContentsMargins(6, 5, 6, 5)
        histogram_layout.setSpacing(2)
        histogram_title = QLabel("▥  Signal Histogram")
        histogram_title.setStyleSheet(
            "font-size: 12px; font-weight: 700; color: #E8F2FF; background: transparent;"
        )
        histogram_layout.addWidget(histogram_title)
        self.histogram_widget = SignalHistogramWidget()
        histogram_layout.addWidget(
            self.histogram_widget, 0, Qt.AlignmentFlag.AlignHCenter
        )
        histogram_card.setFixedSize(216, 226)

        log_histogram_row = QHBoxLayout()
        log_histogram_row.setSpacing(8)
        log_histogram_row.addWidget(log_card, 1)
        log_histogram_row.addWidget(histogram_card, 0)
        root.addLayout(log_histogram_row)

        # Diagnostic report remains available but does not compete with the
        # acquisition workspace. It is retained for initialization errors.
        diagnostics_card = QFrame()
        diagnostics_card.setObjectName("diagnosticsCard")
        diagnostics_layout = QVBoxLayout(diagnostics_card)
        diagnostics_layout.setContentsMargins(8, 5, 8, 5)
        self.status_label = QLabel("Initializing DLL…")
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet("font-family: Consolas; font-size: 9px; color: #AFC2CE; background: #0A1723; padding: 5px;")
        diagnostics_layout.addWidget(self.status_label)
        diagnostics_card.hide()
        root.addWidget(diagnostics_card)

        self.setStyleSheet("""
            QMainWindow, QWidget { background: #071321; color: #E6EFFB; font-family: "Segoe UI"; font-size: 12px; }
            QScrollArea { border: none; background: #071321; }
            QScrollArea > QWidget > QWidget { background: #071321; }
            QFrame#topHeader { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #17263B,stop:1 #101D30); border: 1px solid #30445F; border-radius: 10px; }
            QFrame#panelCard { background: #142338; border: 1px solid #31506F; border-radius: 9px; }
            QFrame#metricCard { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #1B2D45,stop:1 #142338); border: 1px solid #304A68; border-radius: 9px; }
            QFrame#plotCard { background: #101E30; border: 1px solid #304B68; border-radius: 9px; }
            QFrame#footerBar { background: #101E30; border: 1px solid #304B68; border-radius: 8px; }
            QFrame#logCard { background: #101E30; border: 1px solid #304B68; border-radius: 8px; }
            QLabel { color: #E2ECF8; background: transparent; }
            QLineEdit { background: #091625; color: #F1F6FF; border: 1px solid #344F6D; border-radius: 6px; padding: 4px 7px; min-height: 17px; }
            QLineEdit:hover { border-color: #52799B; }
            QLineEdit:focus { border: 1px solid #31CBE6; }
            QComboBox { background: #091625; color: #F1F6FF; border: 1px solid #344F6D; border-radius: 6px; padding: 4px 7px; min-height: 18px; }
            QComboBox:hover { border-color: #52799B; }
            QComboBox::drop-down { border: none; width: 22px; }
            QComboBox QAbstractItemView { background: #142338; color: #F1F6FF; border: 1px solid #405D7A; selection-background-color: #126D8C; }
            QPushButton { background: #263C59; color: #F0F6FF; border: 1px solid #3A5878; border-radius: 6px; padding: 4px 7px; font-weight: 650; min-height: 16px; }
            QPushButton:hover { background: #345271; border-color: #4ECDE4; }
            QPushButton:pressed { background: #1B304A; }
            QPushButton:disabled { background: #253447; color: #75869B; border: 1px solid #34445A; }
            QToolTip { background: #172B40; color: #F0F7FF; border: 1px solid #4C7193; padding: 5px; }
        """)

        # Context help for all interactive controls.
        tooltips = {
            self.exposure_edit: "Exposure / accumulation time in milliseconds. Enter a positive value, then click Apply Exposure.",
            self.readouts_edit: "Number of frames (readouts) accumulated for one measurement. Must be a positive integer.",
            self.sync_combo: "Select the camera synchronization mode. Hover over an item to see its complete name.",
            self.set_exposure_button: "Write the requested exposure time to the camera and read back the actual value.",
            self.set_readouts_button: "Write the requested number of readouts to the camera and verify the result.",
            self.set_sync_button: "Apply the selected synchronization mode and verify the mode reported by the camera.",
            self.acquire_button: "Acquire one measurement using the current camera settings.",
            self.measurement_count_edit: "Number of sequential measurements to acquire. Enter a positive integer.",
            self.start_multiple_button: "Start the requested sequence of measurements. Each frame is acquired separately.",
            self.settings_button: "Show or hide camera acquisition parameters.",
            self.about_button: "Information about this Python SDK integration example.",
            self.reset_zoom_button: "Reset the signal plot to its automatic X and Y ranges.",
        }
        for widget, tip in tooltips.items():
            widget.setToolTip(tip)
        for index, (mode_name, _mode_value) in enumerate(SYNC_MODES):
            self.sync_combo.setItemData(index, mode_name, Qt.ItemDataRole.ToolTipRole)
        self.sync_combo.currentIndexChanged.connect(self.update_sync_tooltip)
        self.update_sync_tooltip()

    def update_sync_tooltip(self, *_):
        """Show the complete synchronization mode even if the combo text is clipped."""
        full_name = self.sync_combo.currentText()
        self.sync_combo.setToolTip(full_name or "Select synchronization mode")

    def log_message(self, message, level="INFO"):
        """Append a timestamped entry to the single application event log."""
        if not hasattr(self, "event_log"):
            return
        timestamp = time.strftime("%H:%M:%S")
        raw_message = str(message)
        if level == "INFO":
            if "[ERROR]" in raw_message or raw_message.lstrip().startswith(("ERROR:", "ACQUISITION ERROR", "ACQUISITION STATUS ERROR")):
                level = "ERROR"
            elif "[WARNING]" in raw_message or raw_message.lstrip().startswith("WARNING:"):
                level = "WARNING"
        safe_message = html.escape(raw_message).replace("\n", "<br>")
        colors = {"INFO": "#F2F6FC", "OK": "#75F0B5", "WARNING": "#FFD479", "ERROR": "#FF9292"}
        color = colors.get(level, colors["INFO"])
        self.event_log.append(
            f'<span style="color:#A9BBCB">[{timestamp}]</span> '
            f'<span style="color:{color}; font-weight:600">[{level}]</span> '
            f'<span style="color:#F2F6FC">{safe_message}</span>'
        )
        self.event_log.verticalScrollBar().setValue(self.event_log.verticalScrollBar().maximum())

    @staticmethod
    def caption_style():
        return (
            "font-size: 10px; font-weight: 750; letter-spacing: 1.4px; "
            "color: #7895A8; background: transparent; padding: 2px 0;"
        )

    @staticmethod
    def device_value_style():
        return (
            "font-size: 16px; font-weight: 650; color: #F0F7FA; "
            "background: transparent; padding: 3px 0;"
        )

    @staticmethod
    def connection_style(connected):
        color = "#31E58A" if connected else "#F0B66D"
        return (
            f"font-size: 10px; font-weight: 800; color: {color}; "
            "background: transparent; padding: 3px 4px;"
        )

    @staticmethod
    def make_separator():
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #263E50; background: #263E50; max-height: 1px; border: none;")
        return line

    @staticmethod
    def combo_style():
        return """
            QComboBox { background: #0A1723; color: #F2F7FA; border: 1px solid #304B60; border-radius: 9px; padding: 4px 7px; min-height: 18px; }
            QComboBox:hover { border-color: #47758A; }
            QComboBox QAbstractItemView { background: #142536; color: #F2F7FA; selection-background-color: #087F83; }
        """

    def scroll_to_settings(self):
        visible = self.settings_card.isVisible()
        self.settings_card.setVisible(not visible)
        self.settings_button.setText("Show Settings" if visible else "Hide Settings")
        self.settings_button.setToolTip("Show acquisition settings" if visible else "Hide acquisition settings")
        if not visible:
            self.scroll_area.ensureWidgetVisible(self.settings_card)

    def show_about(self):
        QMessageBox.about(
            self,
            "About SensorBridge SDK",
            "<div style='font-family:Segoe UI; color:#DCE8EF;'>"
            "<h2 style='color:#42DCC5;'>SensorBridge SDK</h2>"
            "Python example demonstrating integration with the CCD camera DLL.<br><br>"
            "This application is an SDK integration example, not a standalone spectrometer product."
            "</div>"
        )

    # --------------------------------------------------
    # Styles
    # --------------------------------------------------

    @staticmethod
    def section_style():
        return (
            "font-size: 14px; font-weight: 750; color: #E8F3F7; "
            "background: transparent; padding: 1px 0 7px 0;"
        )

    @staticmethod
    def secondary_button_style():
        return """
            QPushButton { background: #1A3447; color: #D9E9F0; border: 1px solid #38566A; border-radius: 9px; padding: 4px 8px; font-weight: 650; }
            QPushButton:hover { background: #24485C; border-color: #42DCC5; }
            QPushButton:pressed { background: #122A3A; }
        """

    @staticmethod
    def input_style():
        return """
            QLineEdit { background: #0A1723; color: #F2F7FA; border: 1px solid #304B60; border-radius: 9px; padding: 4px 7px; min-height: 17px; }
            QLineEdit:hover { border-color: #47758A; }
            QLineEdit:focus { border: 1px solid #42DCC5; }
        """

    @staticmethod
    def button_style():
        return """
            QPushButton { background: #087F83; color: #F5FFFF; border: 1px solid #159A9A; border-radius: 9px; padding: 5px 10px; font-weight: 700; }
            QPushButton:hover { background: #0B9A98; border-color: #54E6D0; }
            QPushButton:pressed { background: #06686E; }
            QPushButton:disabled { background: #263744; color: #82939E; border: 1px solid #344957; }
        """

    @staticmethod
    def primary_button_style():
        return "QPushButton { background: #28B8D8; color: #062333; border: 1px solid #42D6F1; border-radius: 6px; padding: 5px; font-weight: 750; } QPushButton:hover { background: #48D0EA; } QPushButton:disabled { background: #34495B; color: #8294A6; }"

    @staticmethod
    def green_button_style():
        return "QPushButton { background: #1FA879; color: #F4FFFA; border: 1px solid #35C995; border-radius: 6px; padding: 5px; font-weight: 750; } QPushButton:hover { background: #29BD8A; } QPushButton:disabled { background: #34495B; color: #8294A6; }"

    @staticmethod
    def value_style():
        return """
            font-size: 16px; font-weight: 700; color: #58E6C8;
            background: #0B1925; border: 1px solid #203B4D;
            padding: 11px 13px; border-radius: 9px;
        """

    @staticmethod
    def info_label_style():
        return """
            font-size: 10px; color: #B9CBD5;
            background: #0B1925; border: 1px solid #203B4D;
            padding: 4px 7px; border-radius: 6px;
        """

    @staticmethod
    def configure_info_label(label):
        label.setWordWrap(True)
        label.setMinimumHeight(30)
        label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        label.setStyleSheet(MainWindow.info_label_style())

    # --------------------------------------------------
    # DLL initialization
    # --------------------------------------------------

    def initialize_dll(self):

        self.log_message("Camera / DLL initialization started.")
        report = []

        report.append("=== DLL INITIALIZATION ===")
        report.append("")

        if not DLL_PATH.exists():
            report.append("[ERROR] DLL file not found:")
            report.append(str(DLL_PATH))
            self.show_report(report)
            return

        try:
            self.dll = ctypes.WinDLL(str(DLL_PATH))
            report.append("[OK] DLL loaded successfully")

        except OSError as error:
            report.append("[ERROR] Cannot load DLL")
            report.append(str(error))
            self.show_report(report)
            return

        try:
            self.configure_dll_functions()

        except AttributeError as error:
            report.append("[ERROR] DLL function not found")
            report.append(str(error))
            self.show_report(report)
            return

        report.append("[OK] DLL function declarations configured")
        report.append("")

        # CCD_Init

        report.append("=== DEVICE INITIALIZATION ===")

        device_count = ctypes.c_int(0)

        try:
            hwnd = int(self.winId())

            init_result = self.dll.CCD_Init(
                ctypes.c_void_p(hwnd),
                None,
                ctypes.byref(device_count),
            )

        except Exception as error:
            report.append("[ERROR] CCD_Init call failed")
            report.append(str(error))
            self.show_report(report)
            return

        if not init_result:
            report.append("[ERROR] CCD_Init returned FALSE")
            self.show_report(report)
            return

        report.append("[OK] CCD_Init SUCCESS")
        report.append(f"Detected devices: {device_count.value}")

        if device_count.value <= 0:
            report.append("[WARNING] No devices detected")
            self.show_report(report)
            return

        self.device_id = 0
        report.append(f"Device ID: {self.device_id}")

        try:
            hit_test = self.dll.CCD_HitTest(self.device_id)

        except Exception as error:
            report.append("[ERROR] CCD_HitTest call failed")
            report.append(str(error))
            self.show_report(report)
            return

        if not hit_test:
            report.append("[ERROR] CCD_HitTest: NOT AVAILABLE")
            self.show_report(report)
            return

        self.device_available = True
        self.connection_state_label.setText("●  CONNECTED")
        self.connection_state_label.setStyleSheet(self.connection_style(True))

        report.append("[OK] CCD_HitTest: AVAILABLE")
        report.append("")

        report.append("=== DEVICE INFORMATION ===")
        self.read_device_information(report)

        report.append("")
        report.append("=== DEVICE PARAMETERS ===")
        self.read_device_parameters(report)

        # Initialize control displays from current device values.

        self.refresh_actual_values()

        self.set_exposure_button.setEnabled(True)
        self.set_readouts_button.setEnabled(True)
        self.sync_combo.setEnabled(True)
        self.set_sync_button.setEnabled(True)
        self.acquire_button.setEnabled(True)
        self.start_multiple_button.setEnabled(True)

        self.show_report(report)

    # --------------------------------------------------
    # DLL function declarations
    # --------------------------------------------------

    def configure_dll_functions(self):

        self.dll.CCD_Init.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_int),
        ]
        self.dll.CCD_Init.restype = ctypes.c_bool

        self.dll.CCD_HitTest.argtypes = [
            ctypes.c_int,
        ]
        self.dll.CCD_HitTest.restype = ctypes.c_bool

        self.dll.CCD_GetSerialNumber.argtypes = [
            ctypes.c_int,
        ]
        self.dll.CCD_GetSerialNumber.restype = ctypes.c_char_p

        # Important: c_wchar_p returns a Python string.
        # Do not call decode() on this result.

        self.dll.CCD_GetSensorName.argtypes = [
            ctypes.c_int,
        ]
        self.dll.CCD_GetSensorName.restype = ctypes.c_wchar_p

        self.dll.CCD_GetParameter.argtypes = [
            ctypes.c_int,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_float),
        ]
        self.dll.CCD_GetParameter.restype = ctypes.c_bool

        # CCD_SetParameter(ID, dwPrmID, Single): Boolean

        self.dll.CCD_SetParameter.argtypes = [
            ctypes.c_int,
            ctypes.c_uint32,
            ctypes.c_float,
        ]
        self.dll.CCD_SetParameter.restype = ctypes.c_bool

        # Measurement functions.
        # DWORD data samples and status values are unsigned 32-bit integers.

        self.dll.CCD_InitMeasuringData.argtypes = [
            ctypes.c_int,
            ctypes.POINTER(ctypes.c_uint32),
        ]
        self.dll.CCD_InitMeasuringData.restype = ctypes.c_bool

        self.dll.CCD_StartMeasuring.argtypes = [
            ctypes.c_int,
        ]
        self.dll.CCD_StartMeasuring.restype = ctypes.c_bool

        self.dll.CCD_GetMeasureStatus.argtypes = [
            ctypes.c_int,
            ctypes.POINTER(ctypes.c_uint32),
        ]
        self.dll.CCD_GetMeasureStatus.restype = ctypes.c_bool

    # --------------------------------------------------
    # Read device information
    # --------------------------------------------------

    def read_device_information(self, report):

        try:
            serial_number = self.dll.CCD_GetSerialNumber(
                self.device_id
            )

            if serial_number:
                serial_number = serial_number.decode(
                    "mbcs",
                    errors="replace"
                )
            else:
                serial_number = "Unavailable"

        except Exception as error:
            serial_number = f"Read error: {error}"

        self.serial_number_label.setText(str(serial_number))
        report.append(f"Serial number: {serial_number}")

        try:
            sensor_name = self.dll.CCD_GetSensorName(
                self.device_id
            )

            if not sensor_name:
                sensor_name = "Unavailable"

        except Exception as error:
            sensor_name = f"Read error: {error}"

        self.sensor_name_label.setText(str(sensor_name))
        # Tooltip shows the full name when it is wrapped onto several lines.
        self.sensor_name_label.setToolTip(str(sensor_name))
        report.append(f"Sensor name: {sensor_name}")

    # --------------------------------------------------
    # Read one parameter
    # --------------------------------------------------

    def get_parameter(self, parameter_id):

        value = ctypes.c_float(0.0)

        try:
            result = self.dll.CCD_GetParameter(
                self.device_id,
                parameter_id,
                ctypes.byref(value),
            )

            if not result:
                return None

            return value.value

        except Exception:
            return None

    # --------------------------------------------------
    # Write one parameter
    # --------------------------------------------------

    def set_parameter(self, parameter_id, value):

        try:
            result = self.dll.CCD_SetParameter(
                self.device_id,
                parameter_id,
                ctypes.c_float(value),
            )

            return bool(result)

        except Exception:
            return False

    # --------------------------------------------------
    # Format numeric parameter
    # --------------------------------------------------

    @staticmethod
    def format_parameter(value):

        if value is None:
            return "Read error"

        if abs(value - round(value)) < 0.0001:
            return str(int(round(value)))

        return f"{value:g}"

    # --------------------------------------------------
    # Read all device parameters
    # --------------------------------------------------

    def read_device_parameters(self, report):

        parameters = [
            ("Digit capacity", PRM_DIGIT),
            ("Pixel timing", PRM_PIXELRATE),
            ("Readouts", PRM_READOUTS),
            ("Exposure time (ms)", PRM_EXPTIME),
            ("Synchronization", PRM_SYNCHR),
            ("Horizontal pixels", PRM_NUMPIXELSH),
            ("Vertical pixels", PRM_NUMPIXELSV),
        ]

        for name, parameter_id in parameters:

            value = self.get_parameter(parameter_id)

            if parameter_id == PRM_SYNCHR:

                if value is None:
                    text_value = "Read error"

                else:
                    sync_value = int(round(value))

                    text_value = SYNC_NAMES.get(
                        sync_value,
                        f"Unknown (0x{sync_value:X})"
                    )

            else:
                text_value = self.format_parameter(value)

            report.append(f"{name}: {text_value}")

    # --------------------------------------------------
    # Refresh actual values in controls
    # --------------------------------------------------

    def refresh_actual_values(self):

        # Exposure

        exposure = self.get_parameter(PRM_EXPTIME)

        if exposure is not None:
            if hasattr(self, "metric_exposure_label"):
                self.metric_exposure_label.setText(f"{exposure:.2f} ms")

        # Readouts

        readouts = self.get_parameter(PRM_READOUTS)

        if readouts is not None:

            self.readouts_edit.setText(
                self.format_parameter(readouts)
            )

        # Synchronization

        sync_value = self.get_parameter(PRM_SYNCHR)

        if sync_value is not None:

            sync_code = int(round(sync_value))

            sync_name = SYNC_NAMES.get(
                sync_code,
                f"Unknown (0x{sync_code:X})"
            )


            index = self.sync_combo.findData(sync_code)

            if index >= 0:
                self.sync_combo.setCurrentIndex(index)

    # --------------------------------------------------
    # Set exposure time
    # --------------------------------------------------

    def set_exposure_time(self):

        if not self.device_available:
            return

        text_value = self.exposure_edit.text().strip()
        text_value = text_value.replace(",", ".")

        if not text_value:
            self.exposure_edit.setFocus()
            self.log_message("Exposure time was not entered.", "WARNING")
            return

        try:
            requested_value = float(text_value)

        except ValueError:
            self.log_message(
                "Invalid exposure time. Enter a numeric value in milliseconds."
            )
            return

        if not math.isfinite(requested_value) or requested_value <= 0:
            self.log_message(
                "Exposure time must be a positive finite number."
            )
            return

        self.set_exposure_button.setEnabled(False)

        self.log_message(
            f"Requested exposure: {self.format_parameter(requested_value)} ms. "
            "Applying..."
        )


        write_result = self.set_parameter(
            PRM_EXPTIME,
            requested_value
        )

        if not write_result:
            self.log_message(
                "ERROR: CCD_SetParameter returned FALSE."
            )
            self.set_exposure_button.setEnabled(True)
            return

        actual_value = self.get_parameter(PRM_EXPTIME)

        if actual_value is None:
            self.log_message(
                "WARNING: Parameter was accepted, but actual exposure "
                "could not be read."
            )
            self.set_exposure_button.setEnabled(True)
            return


        difference = actual_value - requested_value

        if abs(difference) < 0.0001:
            result_text = (
                "Exposure successfully set. "
                "The actual value matches the requested value."
            )
        else:
            result_text = (
                "Exposure successfully set. "
                "The device selected the nearest supported value."
            )

        self.log_message(
            f"{result_text}\n"
            f"Requested: {self.format_parameter(requested_value)} ms\n"
            f"Actual: {self.format_parameter(actual_value)} ms\n"
            f"Difference: {difference:+.6g} ms"
        )

        self.set_exposure_button.setEnabled(True)

    # --------------------------------------------------
    # Set readouts
    # --------------------------------------------------

    def set_readouts(self):

        if not self.device_available:
            return

        text_value = self.readouts_edit.text().strip()

        if not text_value:
            self.readouts_edit.setFocus()
            self.log_message("Readouts count was not entered.", "WARNING")
            return

        try:
            requested_value = int(text_value)

        except ValueError:
            self.log_message(
                "Invalid value. Enter a positive integer."
            )
            return

        if requested_value <= 0:
            self.log_message(
                "Readouts must be a positive integer."
            )
            return

        self.set_readouts_button.setEnabled(False)

        self.log_message(
            f"Requested readouts: {requested_value}. Applying..."
        )


        write_result = self.set_parameter(
            PRM_READOUTS,
            requested_value
        )

        if not write_result:
            self.log_message(
                "ERROR: CCD_SetParameter returned FALSE."
            )
            self.set_readouts_button.setEnabled(True)
            return

        actual_value = self.get_parameter(PRM_READOUTS)

        if actual_value is None:
            self.log_message(
                "WARNING: Parameter was accepted, but actual readouts "
                "could not be read."
            )
            self.set_readouts_button.setEnabled(True)
            return


        if abs(actual_value - requested_value) < 0.0001:
            result_text = (
                "Readouts successfully set. "
                "The actual value matches the requested value."
            )
        else:
            result_text = (
                "Readouts successfully set. "
                "The device returned a different actual value."
            )

        self.log_message(
            f"{result_text}\n"
            f"Requested: {requested_value}\n"
            f"Actual: {self.format_parameter(actual_value)}"
        )

        self.set_readouts_button.setEnabled(True)

    # --------------------------------------------------
    # Set synchronization
    # --------------------------------------------------

    def set_synchronization(self):

        if not self.device_available:
            return

        requested_value = self.sync_combo.currentData()
        requested_name = self.sync_combo.currentText()

        if requested_value is None:
            self.log_message(
                "ERROR: No synchronization mode selected."
            )
            return

        self.set_sync_button.setEnabled(False)

        self.log_message(
            f"Requested mode: {requested_name}. Applying..."
        )


        write_result = self.set_parameter(
            PRM_SYNCHR,
            requested_value
        )

        if not write_result:
            self.log_message(
                "ERROR: CCD_SetParameter returned FALSE."
            )
            self.set_sync_button.setEnabled(True)
            return

        actual_value = self.get_parameter(PRM_SYNCHR)

        if actual_value is None:
            self.log_message(
                "WARNING: Parameter was accepted, but actual "
                "synchronization mode could not be read."
            )
            self.set_sync_button.setEnabled(True)
            return

        actual_code = int(round(actual_value))

        actual_name = SYNC_NAMES.get(
            actual_code,
            f"Unknown (0x{actual_code:X})"
        )


        if actual_code == requested_value:
            result_text = (
                "Synchronization successfully set and verified."
            )
        else:
            result_text = (
                "WARNING: The actual synchronization mode "
                "differs from the requested mode."
            )

        self.log_message(
            f"{result_text}\n"
            f"Requested: {requested_name}\n"
            f"Actual: {actual_name}"
        )

        # Reflect the actual mode in the combo box.
        actual_index = self.sync_combo.findData(actual_code)

        if actual_index >= 0:
            self.sync_combo.setCurrentIndex(actual_index)

        self.set_sync_button.setEnabled(True)

    # --------------------------------------------------
    # Single acquisition
    # --------------------------------------------------

    def get_measurement_dimensions(self):
        """
        Read image dimensions and readout count from the device.
        DLL returns these parameters as Single values, so validate
        that they represent positive integer quantities.
        """

        width_value = self.get_parameter(PRM_NUMPIXELSH)
        height_value = self.get_parameter(PRM_NUMPIXELSV)
        readouts_value = self.get_parameter(PRM_READOUTS)

        values = (
            ("Horizontal pixels", width_value),
            ("Vertical pixels", height_value),
            ("Readouts", readouts_value),
        )

        dimensions = {}

        for name, value in values:
            if value is None:
                raise RuntimeError(
                    f"Cannot read {name.lower()} from the device."
                )

            if not math.isfinite(value) or value <= 0:
                raise RuntimeError(
                    f"Invalid {name.lower()} value: {value}"
                )

            rounded_value = int(round(value))

            if abs(value - rounded_value) > 0.0001:
                raise RuntimeError(
                    f"{name} must be an integer, received {value}."
                )

            dimensions[name] = rounded_value

        return (
            dimensions["Horizontal pixels"],
            dimensions["Vertical pixels"],
            dimensions["Readouts"],
        )

    def set_acquisition_controls_enabled(self, enabled):
        """Enable controls only when no measurement is in progress."""

        can_acquire = enabled and self.device_available and not self.acquisition_faulted
        self.acquire_button.setEnabled(can_acquire)
        self.start_multiple_button.setEnabled(can_acquire)
        self.measurement_count_edit.setEnabled(can_acquire)
        self.set_exposure_button.setEnabled(enabled and self.device_available)
        self.set_readouts_button.setEnabled(enabled and self.device_available)
        self.sync_combo.setEnabled(enabled and self.device_available)
        self.set_sync_button.setEnabled(enabled and self.device_available)

    def start_acquisition(self):
        """Start one ordinary acquisition using the common sequence engine."""
        self.start_acquisition_sequence(1)

    def start_multiple_acquisition(self):
        """Start N separate ordinary acquisitions (not hardware stream mode)."""
        try:
            count_text = self.measurement_count_edit.text().strip()
            if not count_text or not count_text.isdecimal():
                raise ValueError("Number of measurements must be a positive integer.")
            count = int(count_text)
            if count <= 0:
                raise ValueError("Number of measurements must be greater than zero.")
        except (ValueError, OverflowError) as error:
            self.log_message(f"Invalid measurement count: {error}", "WARNING")
            return

        self.start_acquisition_sequence(count)

    def start_acquisition_sequence(self, count):
        if not self.device_available or self.acquisition_active:
            return

        if self.acquisition_faulted:
            return

        self.sequence_target = count
        self.sequence_completed = 0
        self.sequence_sample_count = 0
        self.last_frame_data = None
        self.log_message(f"Starting acquisition sequence: {count} measurement(s).")

        try:
            width, height, readouts = self.get_measurement_dimensions()
            sample_count = width * height * readouts
            if sample_count <= 0:
                raise RuntimeError("Calculated sample count is zero.")

            buffer_bytes = sample_count * ctypes.sizeof(ctypes.c_uint32)
            if buffer_bytes > sys.maxsize:
                raise RuntimeError("Measurement buffer is too large for this Python process.")

            self.sequence_sample_count = sample_count

            if not self.dll.CCD_HitTest(self.device_id):
                raise RuntimeError("CCD_HitTest returned FALSE.")

            # Reuse the existing buffer when it has enough capacity. Allocate
            # a larger one only when the current dimensions require it.
            if (self.acquisition_buffer is None or
                    self.acquisition_buffer_size < sample_count):
                self.log_message(f"Allocating measurement buffer for {sample_count:,} samples.")
                buffer_type = ctypes.c_uint32 * sample_count
                new_buffer = buffer_type()
                self.acquisition_buffer = new_buffer
                self.acquisition_buffer_size = sample_count

            self.set_acquisition_controls_enabled(False)
            self.start_next_measurement()

        except Exception as error:
            self.measure_timer.stop()
            self.acquisition_active = False
            self.log_message(f"Acquisition preparation failed: {error}", "ERROR")
            self.set_acquisition_controls_enabled(True)

    def start_next_measurement(self):
        """Initialize and start the next frame using the retained ctypes buffer."""
        if self.acquisition_buffer is None:
            self.handle_acquisition_status_error("Measurement buffer is missing.")
            return

        buffer_pointer = ctypes.cast(
            self.acquisition_buffer,
            ctypes.POINTER(ctypes.c_uint32),
        )

        try:
            if not self.dll.CCD_InitMeasuringData(self.device_id, buffer_pointer):
                raise RuntimeError("CCD_InitMeasuringData returned FALSE.")

            # Keep the buffer reference alive throughout the DLL operation.
            if not self.dll.CCD_StartMeasuring(self.device_id):
                self.handle_acquisition_status_error(
                    "CCD_StartMeasuring returned FALSE. The buffer is retained."
                )
                return

            self.acquisition_active = True
            self.measure_started_at = time.perf_counter()
            frame_number = self.sequence_completed + 1
            self.log_message(f"Measurement {frame_number}/{self.sequence_target}: acquisition started.")
            self.measure_timer.start()

        except Exception as error:
            self.handle_acquisition_status_error(str(error))

    def poll_measurement_status(self):
        """
        Called periodically by QTimer. One status query per timer event
        keeps the Qt event loop responsive.
        """

        if not self.acquisition_active:
            self.measure_timer.stop()
            return

        status = ctypes.c_uint32(0)

        try:
            status_ok = self.dll.CCD_GetMeasureStatus(
                self.device_id,
                ctypes.byref(status),
            )
        except Exception as error:
            self.handle_acquisition_status_error(
                f"CCD_GetMeasureStatus call failed: {error}"
            )
            return

        if not status_ok:
            self.handle_acquisition_status_error(
                "CCD_GetMeasureStatus returned FALSE."
            )
            return

        if status.value == 1:  # STATUS_WAIT_DATA
            return

        if status.value == 2:  # STATUS_WAIT_TRIG
            return

        if status.value == 3:  # STATUS_DATA_READY
            self.finish_acquisition()
            return

        self.handle_acquisition_status_error(
            f"Unknown measurement status: {status.value}."
        )

    def finish_acquisition(self):
        self.measure_timer.stop()

        if self.acquisition_buffer is None:
            self.handle_acquisition_status_error(
                "Measurement completed, but the data buffer is missing."
            )
            return

        self.acquisition_active = False
        elapsed = time.perf_counter() - self.measure_started_at

        # Copy the completed frame before reusing the same buffer for the
        # next measurement. The Python list is independent of DLL memory.
        self.last_frame_data = [int(value) for value in
                                self.acquisition_buffer[:self.sequence_sample_count]]
        self.plot_widget.set_data(self.last_frame_data)
        self.histogram_widget.set_data(self.last_frame_data)

        self.sequence_completed += 1
        sample_count = len(self.last_frame_data)
        if sample_count:
            minimum_value = min(self.last_frame_data)
            maximum_value = max(self.last_frame_data)
            data_range_text = f"Data range: {minimum_value} ... {maximum_value}"
        else:
            data_range_text = "Data buffer is empty."

        self.metric_frame_label.setText(f"{self.sequence_completed:06d}")
        if sample_count:
            self.metric_max_label.setText(f"{maximum_value:,}")
            self.metric_min_label.setText(f"{minimum_value:,}")
            self.metric_mean_label.setText(f"{sum(self.last_frame_data) / sample_count:.0f}")
        exposure_value = self.get_parameter(PRM_EXPTIME)
        if exposure_value is not None:
            self.metric_exposure_label.setText(f"{exposure_value:.2f} ms")
        self.footer_status_label.setText("●  Acquisition in progress" if self.sequence_completed < self.sequence_target else "●  Ready for acquisition")
        self.footer_last_label.setText(f"Last acquisition: {time.strftime('%H:%M:%S')}")
        self.footer_time_label.setText(f"Acquisition time: {elapsed * 1000:.1f} ms")
        self.log_message(
            f"Measurement {self.sequence_completed}/{self.sequence_target} completed: "
            f"{sample_count:,} samples, {elapsed * 1000:.1f} ms, {data_range_text}.",
            "OK",
        )

        if self.sequence_completed < self.sequence_target:
            # The previous frame has already been copied, so the same ctypes
            # buffer can safely be handed to the DLL again.
            self.start_next_measurement()
            return

        self.log_message(
            f"Acquisition sequence completed: {self.sequence_completed} measurement(s).",
            "OK",
        )
        self.set_acquisition_controls_enabled(True)

    def handle_acquisition_status_error(self, message):
        """
        A status-query error does not prove that the DLL has stopped
        writing to the buffer. Keep the buffer alive and block another
        acquisition rather than risk freeing memory still used by the DLL.
        """

        self.measure_timer.stop()
        self.acquisition_active = False
        self.acquisition_faulted = True

        self.log_message(
            f"Acquisition status error: {message}. Buffer retained; restart required.",
            "ERROR",
        )

        self.set_acquisition_controls_enabled(False)

    # --------------------------------------------------
    # Display report
    # --------------------------------------------------

    def show_report(self, report):

        self.status_label.setText("\n".join(report))
        self.log_message("\n".join(report), "ERROR" if any("[ERROR]" in line for line in report) else "INFO")


# ==================================================
# Application entry point
# ==================================================

def main():

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
