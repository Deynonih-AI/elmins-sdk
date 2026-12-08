"""Custom signal plot and histogram widgets."""
from collections.abc import Sequence

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import (
    QColor, QFont, QLinearGradient, QMouseEvent, QPainter,
    QPainterPath, QPaintEvent, QPen, QWheelEvent,
)
from PySide6.QtWidgets import QSizePolicy, QWidget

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
