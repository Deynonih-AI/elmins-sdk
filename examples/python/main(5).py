import ctypes
import html
import math
import sys
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QMouseEvent,
    QPainter,
    QPainterPath,
    QPaintEvent,
    QPen,
    QWheelEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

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
PRM_NUMPIXELS = 3
PRM_READOUTS = 4
PRM_EXPTIME = 5
PRM_SYNCHR = 6
PRM_NUMPIXELSH = 7
PRM_NUMPIXELSV = 8
PRM_SUMMING = 9
PRM_DEVICEMODE = 10
PRM_STRIPCOUNT = 11
PRM_SENSIT = 14
PRM_DEVICEPROPERTY = 15
PRM_PREBURNING = 16
PRM_SHUTERTIME = 17
PRM_STANDLIGHTERDELAY = 18
PRM_STANDLIGHTERTIME = 19
PRM_SUBMODE = 20
PRM_BYTEFROMWORD = 21
PRM_REGISTERMODE = 22
PRM_SSLS_MODE = 23
PRM_SSLS_PRIORDELAY = 24
PRM_SSLS_DURATION = 25
PRM_SSLS_MODE2 = 26
PRM_SSLS_PRIORDELAY2 = 27
PRM_SSLS_DURATION2 = 28
PRM_SSLS_SHUTTERNUM = 29
PRM_E2V_ROWSHIFTTIME = 30
PRM_E2V_HORDMODE = 31
PRM_DELAY = 32
PRM_DEVICEPROPERTYEXT = 33

PRM_K2000 = 0x1000
PRM_K20001 = 0x1001
PRM_K20002 = 0x1002
PRM_K20003 = 0x1003
PRM_KAdd2000 = 0x1004
PRM_KAdd20002 = 0x1005
PRM_KAdd20003 = 0x1006
PRM_KAdd20004 = 0x1007
PRM_Offset2000 = 0x1008
PRM_Offset20001 = 0x1009
PRM_Offset20002 = 0x1010
PRM_Offset20003 = 0x1011
PRM_SortPixels = 0x1012
PRM_ShiftAGFT = 0x1014
PRM_STANDAGPULSE = 0x1015
PRM_STANDSTOPTIME = 0x1016
PRM_STANDLIGTERPULSE = 0x1017
PRM_STANDADCFIRSTWORD = 0x1018
PRM_STANDADCFIRSTWORD1 = 0x1019
PRM_STANDADCFIRSTWORD2 = 0x1020
PRM_STANDADCFIRSTWORD3 = 0x1021
PRM_KAmpRed = 0x1022
PRM_KRed2000 = 0x1022
PRM_KAmpGreen = 0x1023
PRM_KAmpBlue = 0x1024
PRM_KAmpRed1 = 0x1025
PRM_KAmpGreen1 = 0x1026
PRM_KAmpBlue1 = 0x1027
PRM_KAmpRed2 = 0x1028
PRM_KAmpGreen2 = 0x1029
PRM_KAmpBlue2 = 0x1030
PRM_KAmpRed3 = 0x1031
PRM_KAmpGreen3 = 0x1032
PRM_KAmpBlue3 = 0x1033
PRM_OffsetRed = 0x1034
PRM_OffsetRed2000 = 0x1034
PRM_OffsetGreen = 0x1035
PRM_OffsetBlue = 0x1036
PRM_OffsetRed1 = 0x1037
PRM_OffsetGreen1 = 0x1038
PRM_OffsetBlue1 = 0x1039
PRM_OffsetRed2 = 0x1040
PRM_OffsetGreen2 = 0x1041
PRM_OffsetBlue2 = 0x1042
PRM_OffsetRed3 = 0x1043
PRM_OffsetGreen3 = 0x1044
PRM_OffsetBlue3 = 0x1045


# ==================================================
# Device property flags (PRM_DEVICEPROPERTY = 15)
# ==================================================

DP_SYNCHR_CONTR         = 0x00000001  # SYNCHR_CONTR is enabled
DP_SYNCHR_CONTR_FRS     = 0x00000002  # SYNCHR_CONTR_FRS is enabled
DP_SYNCHR_CONTR_NEG     = 0x00000004  # SYNCHR_CONTR_NEG is enabled
DP_SYNCHR_EXT           = 0x00000008  # SYNCHR_EXT is enabled
DP_SYNCHR_EXT_FRS       = 0x00000010  # SYNCHR_EXT_FRS is enabled
DP_SENSIT               = 0x00000020  # Raised sensitivity mode available
DP_MODEA2               = 0x00000040  # Additional matrix mode DEVICEMODEA2
DP_MODES1               = 0x00000080  # Spectroscopic mode
DP_MODES2               = 0x00000100  # Additional spectroscopic mode
DP_PREBURNING           = 0x00000200  # Preliminary burning available
DP_SHUTER               = 0x00000400  # Electronic shutter property
DP_CLOCKCONTROL         = 0x00000800  # ADC clock frequency control
DP_FASTSCAN             = 0x00001000  # Fast scan mode
DP_STREAMSCAN           = 0x00002000  # Stream scan mode
DP_SENSIT2              = 0x00004000  # Second sensor raised sensitivity
DP_STENDMODE2           = 0x00008000  # Not used
DP_STENDLIGHTERCONTROL  = 0x00010000  # Not used
DP_COLORSENSOR          = 0x00020000  # Color sensor
DP_STREAMSCANBYTE       = 0x00040000  # Byte-per-pixel stream scan mode
DP_STREAMSCANBYTE1      = 0x00080000  # Additional byte-per-pixel stream mode
DP_STREAMSCANBYTE3      = 0x00100000  # Additional byte-per-pixel stream mode
DP_REGISTERMODE         = 0x00200000  # QUADRO register mode
DP_SPIMEMORY            = 0x00400000  # SPI memory
DP_SHUTTER2             = 0x00800000  # External shutter (Solar LS)
DP_SHUTTER3             = 0x01000000  # External shutter (Solar LS)

# Extended DEVICEPROPERTY (PRM_DEVICEPROPERTYEXT = 33)
DP_DELAY                = 0x00000001  # Accumulation delay in microseconds


# ==================================================
# Device modes (PRM_DEVICEMODE = 10)
# ==================================================

DEVICEMODEA1          = 0x0002
DEVICEMODEA2          = 0x0000
DEVICEMODES           = 0x0003
DEVICEMODESTREAM      = 0x0004
DEVICEMODEFASTSCAN    = 0x0010
DEVICEMODESTEND2      = 0x0001
DEVICEMODESTREAMBYTE  = 0x0020
DEVICEMODESTREAMBYTE1 = 0x0040


# ==================================================
# Synchronization modes
# Each entry: (display text, PRM_SYNCHR value, required DEVICEPROPERTY flag)
# flag == 0 means "always available".
# ==================================================

SYNC_MODES = [
    ("No synchronization", 0x01, 0),
    ("Control — first accumulation", 0x20, DP_SYNCHR_CONTR),
    ("Control — every frame", 0x04, DP_SYNCHR_CONTR_FRS),
    ("Control — negative pulse", 0x08, DP_SYNCHR_CONTR_NEG),
    ("External — first frame", 0x10, DP_SYNCHR_EXT),
    ("External — every frame", 0x02, DP_SYNCHR_EXT_FRS),
]

SYNC_NAMES = {
    value: name for name, value, _flag in SYNC_MODES
}


# ==================================================
# Device modes available per DEVICEPROPERTY
# Each entry: (display text, PRM_DEVICEMODE value, required DEVICEPROPERTY flag)
# flag == 0 means "always available".
# ==================================================

DEVICE_MODES = [
    ("Matrix mode #1", DEVICEMODEA1, 0),
    ("Matrix mode #2", DEVICEMODEA2, DP_MODEA2),
    ("Spectroscopic mode", DEVICEMODES, DP_MODES1 | DP_MODES2),
    ("Stream scan mode", DEVICEMODESTREAM, DP_STREAMSCAN),
    ("Fast scan mode", DEVICEMODEFASTSCAN, DP_FASTSCAN),
    ("Stream scan byte mode", DEVICEMODESTREAMBYTE, DP_STREAMSCANBYTE),
    ("Stream scan byte mode 1", DEVICEMODESTREAMBYTE1, DP_STREAMSCANBYTE1),
]

DEVICE_MODE_NAMES = {
    value: name for name, value, _flag in DEVICE_MODES
}


# ==================================================
# Signal plot widget
# ==================================================

class SignalPlotWidget(QWidget):
    """Dependency-free signal plot with mouse zoom and pan."""

    # Class-level annotations let the type checker resolve attributes that
    # are initialized to None in __init__.
    data: list[float]
    x_view: tuple[float, float] | None
    y_view: tuple[float, float] | None
    _plot_bounds: tuple[float, float, float, float] | None
    _drag_start: QPointF | None
    _drag_view: tuple[tuple[float, float], tuple[float, float]] | None

    def __init__(self, parent: QWidget | None = None) -> None:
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

    def set_data(self, values: Sequence[float] | None) -> None:
        self.data = list(values) if values is not None else []
        self.reset_zoom()

    def reset_zoom(self) -> None:
        self.x_view = None
        self.y_view = None
        self._drag_start = None
        self._drag_view = None
        self.update()

    def _auto_ranges(
        self,
    ) -> tuple[tuple[float, float], tuple[float, float]]:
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

    def _current_ranges(
        self,
    ) -> tuple[tuple[float, float], tuple[float, float]]:
        auto_x, auto_y = self._auto_ranges()
        return self.x_view or auto_x, self.y_view or auto_y

    def wheelEvent(self, event: QWheelEvent) -> None:  # noqa: N802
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

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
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

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if (
            self._drag_start is not None
            and self._drag_view is not None
            and self._plot_bounds is not None
        ):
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

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton and self._drag_start is not None:
            self._drag_start = None
            self._drag_view = None
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.reset_zoom()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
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

    # Class-level annotations for the attributes initialized in __init__.
    data: list[int]
    bins: list[int]
    minimum: int
    maximum: int
    max_frequency: int

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.data = []
        self.bins = []
        self.minimum = 0
        self.maximum = 1
        self.max_frequency = 1
        self.setFixedSize(200, 200)
        self.setToolTip(
            "Signal value distribution from the latest scan. "
            "Both axes are scaled automatically."
        )

    def set_data(self, values: Sequence[float] | None) -> None:
        self.data = [int(value) for value in values] if values is not None else []
        self._build_histogram()
        self.update()

    def _build_histogram(self) -> None:
        if not self.data:
            self.bins = []
            self.minimum, self.maximum, self.max_frequency = 0, 1, 1
            return

        self.minimum = min(self.data)
        self.maximum = max(self.data)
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

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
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

    # Class-level annotations for the attributes initialized in __init__.
    # Pyright requires them because this class is not decorated with @final.
    dll: Any
    device_id: int
    device_available: bool
    device_property: int | None

    scan_buffer: ctypes.Array[ctypes.c_uint32] | None
    scan_buffer_size: int
    last_frame_data: list[int] | None
    scan_active: bool
    scan_faulted: bool
    measure_started_at: float

    sequence_target: int
    sequence_completed: int
    sequence_sample_count: int
    measure_timer: QTimer

    # Widgets created in init_ui.
    scroll_area: QScrollArea
    sensor_name_label: QLabel
    serial_number_label: QLabel
    connection_state_label: QLabel
    settings_button: QPushButton
    about_button: QPushButton
    settings_card: QFrame
    exposure_edit: QLineEdit
    readouts_edit: QLineEdit
    sync_combo: QComboBox
    device_mode_combo: QComboBox
    sensitivity_edit: QLineEdit
    shutter_time_edit: QLineEdit
    apply_parameters_button: QPushButton
    measurement_count_edit: QLineEdit
    start_scan_button: QPushButton
    metric_exposure_label: QLabel
    metric_frame_label: QLabel
    metric_max_label: QLabel
    metric_mean_label: QLabel
    metric_min_label: QLabel
    plot_widget: SignalPlotWidget
    reset_zoom_button: QPushButton
    footer_status_label: QLabel
    footer_last_label: QLabel
    footer_time_label: QLabel
    event_log: QTextEdit
    histogram_widget: SignalHistogramWidget
    status_label: QLabel

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "Elmins SDK — Python Integration Example"
        )
        self.resize(760, 850)

        self.dll = None
        self.device_id = 0
        self.device_available = False
        self.device_property = None  # populated after PRM_DEVICEPROPERTY read

        self.scan_buffer = None
        self.scan_buffer_size = 0
        self.last_frame_data = None
        self.scan_active = False
        self.scan_faulted = False
        self.measure_started_at = 0.0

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
        title = QLabel("Elmins SDK")
        title.setStyleSheet("font-size: 13px; font-weight: 750; color: #EDF5FF; background: transparent;")
        subtitle = QLabel("PYTHON INTEGRATION EXAMPLE")
        subtitle.setStyleSheet("font-size: 11px; letter-spacing: 0.2px; color: #9EB5CE; background: transparent;")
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
        self.settings_button.setToolTip("Show or hide scan parameters")
        self.settings_button.setStyleSheet(self.secondary_button_style())
        self.settings_button.clicked.connect(self.scroll_to_settings)
        self.about_button = QPushButton("ⓘ  About")
        self.about_button.setStyleSheet(self.secondary_button_style())
        self.about_button.clicked.connect(self.show_about)
        header_layout.addWidget(self.settings_button)
        header_layout.addWidget(self.about_button)
        root.addWidget(header)

        workspace = QHBoxLayout()
        workspace.setSpacing(7)

        left_column = QVBoxLayout()
        left_column.setSpacing(6)
        left_column.setContentsMargins(0, 0, 0, 0)

        # Scan parameters panel
        self.settings_card = QFrame()
        self.settings_card.setObjectName("panelCard")
        self.settings_card.setFixedWidth(252)
        settings_layout = QVBoxLayout(self.settings_card)
        settings_layout.setContentsMargins(9, 6, 9, 7)
        settings_layout.setSpacing(4)
        settings_title = QLabel("☷  Scan Parameters")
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

        self.exposure_edit = QLineEdit("50.00")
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
        self.sync_combo.setEnabled(False)
        self.sync_combo.setStyleSheet(self.combo_style())
        add_parameter_row("Synchronization", self.sync_combo)

        self.device_mode_combo = QComboBox()
        self.device_mode_combo.setEnabled(False)
        self.device_mode_combo.setStyleSheet(self.combo_style())
        add_parameter_row("Device mode", self.device_mode_combo)

        self.sensitivity_edit = QLineEdit()
        self.sensitivity_edit.setPlaceholderText("Sensitivity")
        self.sensitivity_edit.setMaximumWidth(112)
        self.sensitivity_edit.setStyleSheet(self.input_style())
        add_parameter_row("Sensitivity", self.sensitivity_edit)

        self.shutter_time_edit = QLineEdit("0.00")
        self.shutter_time_edit.setPlaceholderText("ms")
        self.shutter_time_edit.setMaximumWidth(112)
        self.shutter_time_edit.setStyleSheet(self.input_style())
        add_parameter_row("Shutter time, ms", self.shutter_time_edit)

        self.apply_parameters_button = QPushButton("✓  Apply Parameters")
        self.apply_parameters_button.setEnabled(False)
        self.apply_parameters_button.setStyleSheet(self.button_style())
        self.apply_parameters_button.clicked.connect(self.apply_parameters)
        settings_layout.addWidget(self.apply_parameters_button)

        left_column.addWidget(self.settings_card)

        # Scan control panel
        scan_card = QFrame()
        scan_card.setObjectName("panelCard")
        scan_card.setFixedWidth(252)
        scan_layout = QVBoxLayout(scan_card)
        scan_layout.setContentsMargins(9, 6, 9, 7)
        scan_layout.setSpacing(4)
        scan_title = QLabel("▶  Scan Control")
        scan_title.setStyleSheet(self.section_style())
        scan_layout.addWidget(scan_title)

        self.measurement_count_edit = QLineEdit("10")
        self.measurement_count_edit.setPlaceholderText("Number of measurements")
        self.measurement_count_edit.setStyleSheet(self.input_style())
        scan_layout.addWidget(self.measurement_count_edit)

        self.start_scan_button = QPushButton("⟳  Start Scan")
        self.start_scan_button.setEnabled(False)
        self.start_scan_button.setStyleSheet(self.green_button_style())
        self.start_scan_button.clicked.connect(self.start_scan)
        scan_layout.addWidget(self.start_scan_button)

        left_column.addWidget(scan_card)
        left_column.addStretch(1)
        workspace.addLayout(left_column, 0)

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

        footer = QFrame()
        footer.setObjectName("footerBar")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(10, 5, 10, 5)
        self.footer_status_label = QLabel("●  Ready for scan")
        self.footer_status_label.setStyleSheet("font-size: 11px; color: #BFECDD; background: transparent;")
        self.footer_last_label = QLabel("Last scan: —")
        self.footer_time_label = QLabel("Scan time: —")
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
        self.event_log.setPlaceholderText("Camera initialization and scan messages will appear here…")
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
            QLineEdit:disabled { background: #0B121B; color: #66788A; border: 1px solid #22303F; }
            QComboBox { background: #091625; color: #F1F6FF; border: 1px solid #344F6D; border-radius: 6px; padding: 4px 7px; min-height: 18px; }
            QComboBox:hover { border-color: #52799B; }
            QComboBox:disabled { background: #0B121B; color: #66788A; border: 1px solid #22303F; }
            QComboBox::drop-down { border: none; width: 22px; }
            QComboBox QAbstractItemView { background: #142338; color: #F1F6FF; border: 1px solid #405D7A; selection-background-color: #126D8C; }
            QPushButton { background: #263C59; color: #F0F6FF; border: 1px solid #3A5878; border-radius: 6px; padding: 4px 7px; font-weight: 650; min-height: 16px; }
            QPushButton:hover { background: #345271; border-color: #4ECDE4; }
            QPushButton:pressed { background: #1B304A; }
            QPushButton:disabled { background: #253447; color: #75869B; border: 1px solid #34445A; }
            QToolTip { background: #172B40; color: #F0F7FF; border: 1px solid #4C7193; padding: 5px; }
        """)

        tooltips = {
            self.exposure_edit: "Exposure / accumulation time in milliseconds (PRM_EXPTIME). Two decimal places.",
            self.readouts_edit: "Number of frames (readouts) accumulated for one measurement (PRM_READOUTS). Positive integer.",
            self.sync_combo: "Select the camera synchronization mode (PRM_SYNCHR). Only modes supported by the device are listed.",
            self.device_mode_combo: "Device mode (PRM_DEVICEMODE). Only modes supported by the device are listed.",
            self.sensitivity_edit: "Sensitivity (PRM_SENSIT). Integer value.",
            self.shutter_time_edit: "Shutter time in milliseconds (PRM_SHUTERTIME). Two decimal places.",
            self.apply_parameters_button: "Write all enabled parameters and verify by reading them back.",
            self.measurement_count_edit: "Number of sequential measurements to scan. Enter a positive integer.",
            self.start_scan_button: "Start the requested scan sequence of measurements.",
            self.settings_button: "Show or hide camera scan parameters.",
            self.about_button: "Information about this Python SDK integration example.",
            self.reset_zoom_button: "Reset the signal plot to its automatic X and Y ranges.",
        }
        for widget, tip in tooltips.items():
            widget.setToolTip(tip)
        self.sync_combo.currentIndexChanged.connect(self.update_sync_tooltip)
        self.device_mode_combo.currentIndexChanged.connect(self.update_device_mode_tooltip)

    def update_sync_tooltip(self, *_):
        if not self.sync_combo.isEnabled():
            self.sync_combo.setToolTip(
                "Synchronization modes are unavailable for this device."
            )
            return
        full_name = self.sync_combo.currentText()
        self.sync_combo.setToolTip(full_name or "Select synchronization mode")

    def update_device_mode_tooltip(self, *_):
        if not self.device_mode_combo.isEnabled():
            self.device_mode_combo.setToolTip(
                "Device modes are unavailable for this device."
            )
            return
        full_name = self.device_mode_combo.currentText()
        self.device_mode_combo.setToolTip(full_name or "Select device mode")

    def log_message(self, message, level="INFO"):
        if not hasattr(self, "event_log"):
            return
        timestamp = time.strftime("%H:%M:%S")
        raw_message = str(message)
        if level == "INFO":
            if "[ERROR]" in raw_message or raw_message.lstrip().startswith(("ERROR:", "SCAN ERROR", "SCAN STATUS ERROR")):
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
    def connection_style(connected):
        color = "#31E58A" if connected else "#F0B66D"
        return (
            f"font-size: 10px; font-weight: 800; color: {color}; "
            "background: transparent; padding: 3px 4px;"
        )

    @staticmethod
    def combo_style():
        return """
            QComboBox { background: #0A1723; color: #F2F7FA; border: 1px solid #304B60; border-radius: 9px; padding: 4px 7px; min-height: 18px; }
            QComboBox:hover { border-color: #47758A; }
            QComboBox:disabled { background: #0B121B; color: #66788A; border: 1px solid #22303F; }
            QComboBox QAbstractItemView { background: #142536; color: #F2F7FA; selection-background-color: #087F83; }
        """

    def scroll_to_settings(self):
        visible = self.settings_card.isVisible()
        self.settings_card.setVisible(not visible)
        self.settings_button.setText("Show Settings" if visible else "Hide Settings")
        self.settings_button.setToolTip("Show scan settings" if visible else "Hide scan settings")
        if not visible:
            self.scroll_area.ensureWidgetVisible(self.settings_card)

    def show_about(self):
        QMessageBox.about(
            self,
            "About Elmins SR SDK",
            "<div style='font-family:Segoe UI; color:#DCE8EF;'>"
            "<h2 style='color:#42DCC5;'>Elmins-SR SDK</h2>"
            "Python example demonstrating integration with the image camera DLL.<br><br>"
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
            QLineEdit:disabled { background: #0B121B; color: #66788A; border: 1px solid #22303F; }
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
    def green_button_style():
        return "QPushButton { background: #1FA879; color: #F4FFFA; border: 1px solid #35C995; border-radius: 6px; padding: 5px; font-weight: 750; } QPushButton:hover { background: #29BD8A; } QPushButton:disabled { background: #34495B; color: #8294A6; }"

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
        self.read_device_parameters(report)  # also stores device_property

        report.append("")
        report.append("=== DEVICE CAPABILITIES ===")
        self.configure_device_modes(report)

        self.refresh_actual_values()
        self.set_scan_controls_enabled(True)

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

        self.dll.CCD_HitTest.argtypes = [ctypes.c_int]
        self.dll.CCD_HitTest.restype = ctypes.c_bool

        self.dll.CCD_GetSerialNumber.argtypes = [ctypes.c_int]
        self.dll.CCD_GetSerialNumber.restype = ctypes.c_char_p

        self.dll.CCD_GetSensorName.argtypes = [ctypes.c_int]
        self.dll.CCD_GetSensorName.restype = ctypes.c_wchar_p

        self.dll.CCD_GetParameter.argtypes = [
            ctypes.c_int,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_float),
        ]
        self.dll.CCD_GetParameter.restype = ctypes.c_bool

        self.dll.CCD_SetParameter.argtypes = [
            ctypes.c_int,
            ctypes.c_uint32,
            ctypes.c_float,
        ]
        self.dll.CCD_SetParameter.restype = ctypes.c_bool

        self.dll.CCD_InitMeasuringData.argtypes = [
            ctypes.c_int,
            ctypes.POINTER(ctypes.c_uint32),
        ]
        self.dll.CCD_InitMeasuringData.restype = ctypes.c_bool

        self.dll.CCD_StartMeasuring.argtypes = [ctypes.c_int]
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
            serial_number = self.dll.CCD_GetSerialNumber(self.device_id)
            if serial_number:
                serial_number = serial_number.decode("mbcs", errors="replace")
            else:
                serial_number = "Unavailable"
        except Exception as error:
            serial_number = f"Read error: {error}"

        self.serial_number_label.setText(str(serial_number))
        report.append(f"Serial number: {serial_number}")

        try:
            sensor_name = self.dll.CCD_GetSensorName(self.device_id)
            if not sensor_name:
                sensor_name = "Unavailable"
        except Exception as error:
            sensor_name = f"Read error: {error}"

        self.sensor_name_label.setText(str(sensor_name))
        self.sensor_name_label.setToolTip(str(sensor_name))
        report.append(f"Sensor name: {sensor_name}")

    # --------------------------------------------------
    # Parameter access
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

    @staticmethod
    def format_parameter(value):
        if value is None:
            return "Read error"
        if abs(value - round(value)) < 0.0001:
            return str(int(round(value)))
        return f"{value:g}"

    @staticmethod
    def format_time(value):
        if value is None:
            return "Read error"
        return f"{float(value):.2f}"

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
            ("Device mode", PRM_DEVICEMODE),
            ("Sensitivity", PRM_SENSIT),
            ("Shutter time (ms)", PRM_SHUTERTIME),
            ("Device property", PRM_DEVICEPROPERTY),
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
                        f"Unknown (0x{sync_value:02X})"
                    )

            elif parameter_id == PRM_DEVICEMODE:
                if value is None:
                    text_value = "Read error"
                else:
                    dm = int(round(value))
                    dm_name = DEVICE_MODE_NAMES.get(dm, f"Unknown (0x{dm:04X})")
                    text_value = f"{dm_name} (0x{dm:04X})"

            elif parameter_id == PRM_DEVICEPROPERTY:
                if value is None:
                    text_value = "Read error"
                    self.device_property = None
                else:
                    self.device_property = int(round(value))
                    text_value = f"0x{self.device_property:08X}"

            elif parameter_id in (PRM_EXPTIME, PRM_SHUTERTIME):
                text_value = self.format_time(value)

            else:
                text_value = self.format_parameter(value)

            report.append(f"{name}: {text_value}")

    # --------------------------------------------------
    # Capabilities & combos
    # --------------------------------------------------

    def configure_device_modes(self, report=None):
        """Rebuild sync/device mode combos and enable supported fields."""

        dp = self.device_property

        if dp is None:
            self.log_message(
                "Device property is unavailable; enabling all parameter controls.",
                "WARNING",
            )
            self._populate_sync_modes(all_modes=True)
            self._populate_device_modes(all_modes=True)
            self.sensitivity_edit.setEnabled(True)
            self.shutter_time_edit.setEnabled(True)

            if report is not None:
                report.append(
                    "[WARNING] Device property read failed; all parameter "
                    "controls are enabled by default."
                )
            return

        self._populate_sync_modes(all_modes=False)
        self._populate_device_modes(all_modes=False)

        has_sensitivity = bool(dp & DP_SENSIT)
        has_shutter = bool(dp & DP_SHUTER)

        self.sensitivity_edit.setEnabled(has_sensitivity)
        if has_sensitivity:
            self.sensitivity_edit.setToolTip(
                "Sensitivity (PRM_SENSIT). Integer value."
            )
        else:
            self.sensitivity_edit.setToolTip(
                "Sensitivity is not supported by this device (DP_SENSIT is not set)."
            )

        self.shutter_time_edit.setEnabled(has_shutter)
        if has_shutter:
            self.shutter_time_edit.setToolTip(
                "Shutter time in milliseconds (PRM_SHUTERTIME). Two decimal places."
            )
        else:
            self.shutter_time_edit.setToolTip(
                "Shutter time is not supported by this device (DP_SHUTER is not set)."
            )

        if report is not None:
            report.append(f"Sensitivity (DP_SENSIT): {'enabled' if has_sensitivity else 'disabled'}")
            report.append(f"Shutter time (DP_SHUTER): {'enabled' if has_shutter else 'disabled'}")
            report.append(f"Sync modes available: {self.sync_combo.count()}")
            report.append(f"Device modes available: {self.device_mode_combo.count()}")

    def _populate_sync_modes(self, all_modes=False):
        current_value = self.sync_combo.currentData()
        dp = self.device_property or 0
        self.sync_combo.blockSignals(True)
        self.sync_combo.clear()
        for name, value, required_flag in SYNC_MODES:
            if all_modes or required_flag == 0 or (dp & required_flag):
                self.sync_combo.addItem(name, value)
        self.sync_combo.blockSignals(False)

        if current_value is not None:
            idx = self.sync_combo.findData(current_value)
            if idx >= 0:
                self.sync_combo.setCurrentIndex(idx)

        self.update_sync_tooltip()

    def _populate_device_modes(self, all_modes=False):
        current_value = self.device_mode_combo.currentData()
        dp = self.device_property or 0
        self.device_mode_combo.blockSignals(True)
        self.device_mode_combo.clear()
        for name, value, required_flag in DEVICE_MODES:
            if all_modes or required_flag == 0 or (dp & required_flag):
                self.device_mode_combo.addItem(name, value)
        self.device_mode_combo.blockSignals(False)

        if current_value is not None:
            idx = self.device_mode_combo.findData(current_value)
            if idx >= 0:
                self.device_mode_combo.setCurrentIndex(idx)

        self.update_device_mode_tooltip()

    # --------------------------------------------------
    # Refresh actual values in controls
    # --------------------------------------------------

    def refresh_actual_values(self):

        exposure = self.get_parameter(PRM_EXPTIME)
        if exposure is not None:
            self.metric_exposure_label.setText(f"{self.format_time(exposure)} ms")
            self.exposure_edit.setText(self.format_time(exposure))

        readouts = self.get_parameter(PRM_READOUTS)
        if readouts is not None:
            self.readouts_edit.setText(self.format_parameter(readouts))

        sync_value = self.get_parameter(PRM_SYNCHR)
        if sync_value is not None:
            sync_code = int(round(sync_value))
            index = self.sync_combo.findData(sync_code)
            if index >= 0:
                self.sync_combo.setCurrentIndex(index)
            else:
                sync_name = SYNC_NAMES.get(sync_code, f"Unknown (0x{sync_code:02X})")
                self.log_message(
                    f"Current synchronization mode '{sync_name}' is not supported "
                    f"by this device property.",
                    "WARNING",
                )

        device_mode = self.get_parameter(PRM_DEVICEMODE)
        if device_mode is not None:
            dm = int(round(device_mode))
            index = self.device_mode_combo.findData(dm)
            if index >= 0:
                self.device_mode_combo.setCurrentIndex(index)
            else:
                dm_name = DEVICE_MODE_NAMES.get(dm, f"Unknown (0x{dm:04X})")
                self.log_message(
                    f"Current device mode '{dm_name}' is not supported by this device property.",
                    "WARNING",
                )

        sensitivity = self.get_parameter(PRM_SENSIT)
        if sensitivity is not None:
            self.sensitivity_edit.setText(self.format_parameter(sensitivity))

        shutter_time = self.get_parameter(PRM_SHUTERTIME)
        if shutter_time is not None:
            self.shutter_time_edit.setText(self.format_time(shutter_time))

    # --------------------------------------------------
    # Input validation
    # --------------------------------------------------

    @staticmethod
    def parse_float_input(widget, field_name, allow_zero=False):
        text = widget.text().strip().replace(",", ".")
        if not text:
            raise ValueError(f"{field_name} was not entered.")
        try:
            value = float(text)
        except (ValueError, OverflowError):
            raise ValueError(f"Invalid {field_name.lower()}. Enter a numeric value.")
        if not math.isfinite(value):
            raise ValueError(f"{field_name} must be finite.")
        if allow_zero:
            if value < 0:
                raise ValueError(f"{field_name} must be non-negative.")
        elif value <= 0:
            raise ValueError(f"{field_name} must be positive.")
        return value

    @staticmethod
    def parse_int_input(widget, field_name, allow_zero=False):
        text = widget.text().strip()
        if not text:
            raise ValueError(f"{field_name} was not entered.")
        try:
            value = int(text)
        except (ValueError, OverflowError):
            raise ValueError(f"Invalid {field_name.lower()}. Enter an integer.")
        if allow_zero:
            if value < 0:
                raise ValueError(f"{field_name} must be non-negative.")
        elif value <= 0:
            raise ValueError(f"{field_name} must be positive.")
        return value

    # --------------------------------------------------
    # Apply all supported parameters
    # --------------------------------------------------

    def _apply_parameter(self, name, parameter_id, requested_value, requested_text,
                         is_time=False, is_sync=False):
        try:
            write_result = self.set_parameter(parameter_id, requested_value)
        except Exception as error:
            self.log_message(f"{name}: write failed: {error}", "ERROR")
            return False

        if not write_result:
            self.log_message(f"{name}: CCD_SetParameter returned FALSE.", "ERROR")
            return False

        actual_value = self.get_parameter(parameter_id)
        if actual_value is None:
            self.log_message(
                f"{name}: accepted, but actual value could not be read.",
                "WARNING",
            )
            return False

        if is_sync:
            actual_code = int(round(actual_value))
            actual_text = SYNC_NAMES.get(actual_code, f"Unknown (0x{actual_code:02X})")
            match = actual_code == int(requested_value)
        elif is_time:
            actual_text = self.format_time(actual_value)
            match = abs(actual_value - requested_value) < 0.005
        else:
            actual_text = self.format_parameter(actual_value)
            match = abs(actual_value - requested_value) < 0.0001

        if match:
            self.log_message(f"{name}: {requested_text} (actual {actual_text}).", "OK")
        else:
            self.log_message(
                f"{name}: requested {requested_text}, actual {actual_text}.",
                "WARNING",
            )

        return True

    def apply_parameters(self):

        if not self.device_available or self.scan_active:
            return

        # Validate always-enabled fields.
        try:
            exposure = self.parse_float_input(self.exposure_edit, "Exposure time")
            readouts = self.parse_int_input(self.readouts_edit, "Readouts")
        except ValueError as error:
            self.log_message(str(error), "WARNING")
            return

        tasks = [
            ("Exposure time", PRM_EXPTIME, exposure, self.format_time(exposure), True, False),
            ("Readouts", PRM_READOUTS, readouts, str(readouts), False, False),
        ]

        # Sync mode (skip if combo is disabled).
        if self.sync_combo.isEnabled() and self.sync_combo.currentData() is not None:
            sync_value = self.sync_combo.currentData()
            sync_name = self.sync_combo.currentText()
            tasks.append(
                ("Synchronization", PRM_SYNCHR, sync_value, sync_name, False, True)
            )

        # Device mode (skip if combo is disabled).
        if self.device_mode_combo.isEnabled() and self.device_mode_combo.currentData() is not None:
            dm_value = self.device_mode_combo.currentData()
            dm_name = self.device_mode_combo.currentText()
            tasks.append(
                ("Device mode", PRM_DEVICEMODE, dm_value,
                 f"{dm_name} (0x{dm_value:04X})", False, False)
            )

        # Sensitivity (skip if disabled).
        if self.sensitivity_edit.isEnabled():
            try:
                sensitivity = self.parse_int_input(
                    self.sensitivity_edit, "Sensitivity", allow_zero=True
                )
                tasks.append(
                    ("Sensitivity", PRM_SENSIT, sensitivity, str(sensitivity), False, False)
                )
            except ValueError as error:
                self.log_message(str(error), "WARNING")
                return

        # Shutter time (skip if disabled).
        if self.shutter_time_edit.isEnabled():
            try:
                shutter_time = self.parse_float_input(
                    self.shutter_time_edit, "Shutter time", allow_zero=True
                )
                tasks.append(
                    ("Shutter time", PRM_SHUTERTIME, shutter_time,
                     self.format_time(shutter_time), True, False)
                )
            except ValueError as error:
                self.log_message(str(error), "WARNING")
                return

        self.apply_parameters_button.setEnabled(False)
        self.log_message("Applying scan parameters...")

        results = [
            self._apply_parameter(name, pid, value, text, is_time, is_sync)
            for name, pid, value, text, is_time, is_sync in tasks
        ]

        self.refresh_actual_values()
        self.apply_parameters_button.setEnabled(True)

        if all(results):
            self.log_message("Apply Parameters completed successfully.", "OK")
        else:
            self.log_message(
                "Apply Parameters completed with warnings/errors. Check the log above.",
                "WARNING",
            )

    # --------------------------------------------------
    # Scan control state
    # --------------------------------------------------

    def set_scan_controls_enabled(self, enabled):
        ready = enabled and self.device_available and not self.scan_faulted

        self.start_scan_button.setEnabled(ready)
        self.measurement_count_edit.setEnabled(ready)
        self.apply_parameters_button.setEnabled(ready)

        self.exposure_edit.setEnabled(ready)
        self.readouts_edit.setEnabled(ready)

        self.sync_combo.setEnabled(ready and self.sync_combo.count() > 0)
        self.device_mode_combo.setEnabled(ready and self.device_mode_combo.count() > 0)

        dp = self.device_property
        if dp is not None:
            self.sensitivity_edit.setEnabled(ready and bool(dp & DP_SENSIT))
            self.shutter_time_edit.setEnabled(ready and bool(dp & DP_SHUTER))
        else:
            self.sensitivity_edit.setEnabled(ready)
            self.shutter_time_edit.setEnabled(ready)

    # --------------------------------------------------
    # Measurement dimensions
    # --------------------------------------------------

    def get_measurement_dimensions(self):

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
                raise RuntimeError(f"Cannot read {name.lower()} from the device.")
            if not math.isfinite(value) or value <= 0:
                raise RuntimeError(f"Invalid {name.lower()} value: {value}")
            rounded_value = int(round(value))
            if abs(value - rounded_value) > 0.0001:
                raise RuntimeError(f"{name} must be an integer, received {value}.")
            dimensions[name] = rounded_value

        return (
            dimensions["Horizontal pixels"],
            dimensions["Vertical pixels"],
            dimensions["Readouts"],
        )

    # --------------------------------------------------
    # Scan (multi measurement) sequence
    # --------------------------------------------------

    def start_scan(self):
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

        self.start_scan_sequence(count)

    def start_scan_sequence(self, count):
        if not self.device_available or self.scan_active:
            return
        if self.scan_faulted:
            return

        self.sequence_target = count
        self.sequence_completed = 0
        self.sequence_sample_count = 0
        self.last_frame_data = None
        self.log_message(f"Starting scan sequence: {count} measurement(s).")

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

            if self.scan_buffer is None or self.scan_buffer_size < sample_count:
                self.log_message(f"Allocating measurement buffer for {sample_count:,} samples.")
                buffer_type = ctypes.c_uint32 * sample_count
                self.scan_buffer = buffer_type()
                self.scan_buffer_size = sample_count

            self.set_scan_controls_enabled(False)
            self.start_next_measurement()

        except Exception as error:
            self.measure_timer.stop()
            self.scan_active = False
            self.log_message(f"Scan preparation failed: {error}", "ERROR")
            self.set_scan_controls_enabled(True)

    def start_next_measurement(self):

        if self.scan_buffer is None:
            self.handle_scan_status_error("Measurement buffer is missing.")
            return

        buffer_pointer = ctypes.cast(
            self.scan_buffer,
            ctypes.POINTER(ctypes.c_uint32),
        )

        try:
            if not self.dll.CCD_InitMeasuringData(self.device_id, buffer_pointer):
                raise RuntimeError("CCD_InitMeasuringData returned FALSE.")

            if not self.dll.CCD_StartMeasuring(self.device_id):
                self.handle_scan_status_error(
                    "CCD_StartMeasuring returned FALSE. The buffer is retained."
                )
                return

            self.scan_active = True
            self.measure_started_at = time.perf_counter()
            frame_number = self.sequence_completed + 1
            self.log_message(
                f"Measurement {frame_number}/{self.sequence_target}: scan started."
            )
            self.measure_timer.start()

        except Exception as error:
            self.handle_scan_status_error(str(error))

    def poll_measurement_status(self):

        if not self.scan_active:
            self.measure_timer.stop()
            return

        status = ctypes.c_uint32(0)

        try:
            status_ok = self.dll.CCD_GetMeasureStatus(
                self.device_id,
                ctypes.byref(status),
            )
        except Exception as error:
            self.handle_scan_status_error(
                f"CCD_GetMeasureStatus call failed: {error}"
            )
            return

        if not status_ok:
            self.handle_scan_status_error("CCD_GetMeasureStatus returned FALSE.")
            return

        if status.value == 1:  # STATUS_WAIT_DATA
            return
        if status.value == 2:  # STATUS_WAIT_TRIG
            return
        if status.value == 3:  # STATUS_DATA_READY
            self.finish_scan()
            return

        self.handle_scan_status_error(
            f"Unknown measurement status: {status.value}."
        )

    def finish_scan(self):

        self.measure_timer.stop()

        if self.scan_buffer is None:
            self.handle_scan_status_error(
                "Measurement completed, but the data buffer is missing."
            )
            return

        self.scan_active = False
        elapsed = time.perf_counter() - self.measure_started_at

        self.last_frame_data = [
            int(value)
            for value in self.scan_buffer[:self.sequence_sample_count]
        ]
        self.plot_widget.set_data(self.last_frame_data)
        self.histogram_widget.set_data(self.last_frame_data)

        self.sequence_completed += 1
        sample_count = len(self.last_frame_data)

        if sample_count:
            minimum_value = min(self.last_frame_data)
            maximum_value = max(self.last_frame_data)
            data_range_text = f"Data range: {minimum_value} ... {maximum_value}"
        else:
            minimum_value = 0
            maximum_value = 0
            data_range_text = "Data buffer is empty."

        self.metric_frame_label.setText(f"{self.sequence_completed:06d}")

        if sample_count:
            self.metric_max_label.setText(f"{maximum_value:,}")
            self.metric_min_label.setText(f"{minimum_value:,}")
            self.metric_mean_label.setText(f"{sum(self.last_frame_data) / sample_count:.0f}")

        exposure_value = self.get_parameter(PRM_EXPTIME)
        if exposure_value is not None:
            self.metric_exposure_label.setText(f"{self.format_time(exposure_value)} ms")

        if self.sequence_completed < self.sequence_target:
            self.footer_status_label.setText("●  Scan in progress")
        else:
            self.footer_status_label.setText("●  Ready for scan")

        self.footer_last_label.setText(f"Last scan: {time.strftime('%H:%M:%S')}")
        self.footer_time_label.setText(f"Scan time: {elapsed * 1000:.1f} ms")
        self.log_message(
            f"Measurement {self.sequence_completed}/{self.sequence_target} completed: "
            f"{sample_count:,} samples, {elapsed * 1000:.1f} ms, {data_range_text}.",
            "OK",
        )

        if self.sequence_completed < self.sequence_target:
            self.start_next_measurement()
            return

        self.log_message(
            f"Scan sequence completed: {self.sequence_completed} measurement(s).",
            "OK",
        )
        self.set_scan_controls_enabled(True)

    def handle_scan_status_error(self, message):

        self.measure_timer.stop()
        self.scan_active = False
        self.scan_faulted = True

        self.log_message(
            f"Scan status error: {message}. Buffer retained; restart required.",
            "ERROR",
        )

        self.set_scan_controls_enabled(False)

    # --------------------------------------------------
    # Display report
    # --------------------------------------------------

    def show_report(self, report):

        self.status_label.setText("\n".join(report))
        self.log_message(
            "\n".join(report),
            "ERROR" if any("[ERROR]" in line for line in report) else "INFO",
        )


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