#include "MainWindow.h"
#ifdef Q_OS_WIN
#include <windows.h>
#include <dwmapi.h>
#endif
#include <QHBoxLayout>
#include <QVBoxLayout>
#include <QGridLayout>
#include <QFormLayout>
#include <QHeaderView>
#include <QFrame>
#include <QStyle>
#include <QPainter>
#include <QPainterPath>
#include <QMouseEvent>
#include <QWheelEvent>
#include <QResizeEvent>
#include <cmath>

// ================= SignalScopeWidget (Zoom + FullZoom) =================
SignalScopeWidget::SignalScopeWidget(QWidget* parent) : QWidget(parent) {
    setMinimumHeight(260);
    setMouseTracking(true);

    m_btnFullZoom = new QPushButton("Full Zoom", this);
    m_btnFullZoom->setCursor(Qt::PointingHandCursor);
    m_btnFullZoom->setToolTip("Reset horizontal zoom (or double-click on plot)");
    m_btnFullZoom->setStyleSheet(
                "QPushButton { background-color: #1E293B; color: #38BDF8; border: 1px solid #0284C7; "
                "border-radius: 4px; padding: 3px 10px; font-size: 11px; }"
                "QPushButton:hover { background-color: #0284C7; color: #FFFFFF; }"
                "QPushButton:disabled { background-color: #0F172A; color: #475569; border-color: #1E293B; }"
                );
    m_btnFullZoom->setEnabled(false);
    connect(m_btnFullZoom, &QPushButton::clicked, this, &SignalScopeWidget::fullZoom);
}

QRect SignalScopeWidget::plotRect() const {
    return rect().adjusted(52, 34, -20, -28);
}

void SignalScopeWidget::resizeEvent(QResizeEvent* e) {
    QWidget::resizeEvent(e);
    if (m_btnFullZoom) {
        m_btnFullZoom->adjustSize();
        m_btnFullZoom->move(width() - m_btnFullZoom->width() - 20, 6);
    }
}

void SignalScopeWidget::clampViewRange() {
    double span = m_viewEnd - m_viewStart;
    if (span >= 1.0) {
        m_viewStart = 0.0;
        m_viewEnd = 1.0;
    } else {
        if (m_viewStart < 0.0) {
            m_viewEnd -= m_viewStart;
            m_viewStart = 0.0;
        }
        if (m_viewEnd > 1.0) {
            m_viewStart -= (m_viewEnd - 1.0);
            m_viewEnd = 1.0;
        }
        m_viewStart = qMax(0.0, m_viewStart);
        m_viewEnd   = qMin(1.0, m_viewEnd);
    }
    if (m_btnFullZoom) {
        bool isZoomed = (m_viewEnd - m_viewStart) < 0.9999;
        m_btnFullZoom->setEnabled(isZoomed);
    }
}

void SignalScopeWidget::fullZoom() {
    m_viewStart = 0.0;
    m_viewEnd   = 1.0;
    clampViewRange();
    update();
}

void SignalScopeWidget::setData(const QVector<uint32_t>& data, uint32_t maxAdc, int readouts) {
    m_data = data;
    m_maxAdc = qMax<uint32_t>(1, maxAdc);
    m_readouts = qMax(1, readouts);
    update();
}

void SignalScopeWidget::wheelEvent(QWheelEvent* e) {
    if (m_data.size() < 2) return;
    QRect plot = plotRect();
    if (!plot.contains(e->position().toPoint())) return;

    double delta = e->angleDelta().y();
    if (qFuzzyIsNull(delta)) return;

    double factor = (delta > 0) ? 0.75 : 1.333333;
    double span = m_viewEnd - m_viewStart;
    double minSpan = qMin(1.0, 16.0 / m_data.size()); // Zoom down to ~16 pixels
    double newSpan = qBound(minSpan, span * factor, 1.0);

    double mouseRel = qBound(0.0, (e->position().x() - plot.left()) / double(plot.width()), 1.0);
    double anchor = m_viewStart + mouseRel * span;

    m_viewStart = anchor - mouseRel * newSpan;
    m_viewEnd   = m_viewStart + newSpan;
    clampViewRange();
    update();
}

void SignalScopeWidget::mousePressEvent(QMouseEvent* e) {
    QRect plot = plotRect();
    if (!plot.contains(e->pos()) || m_data.size() < 2) return;

    if (e->button() == Qt::LeftButton) {
        m_isSelecting = true;
        m_dragStartX = e->pos().x();
        m_dragCurrX  = e->pos().x();
    } else if (e->button() == Qt::RightButton || e->button() == Qt::MiddleButton) {
        m_isPanning = true;
        m_dragStartX = e->pos().x();
        m_panStartViewStart = m_viewStart;
        m_panStartViewEnd   = m_viewEnd;
        setCursor(Qt::ClosedHandCursor);
    }
    update();
}

void SignalScopeWidget::mouseMoveEvent(QMouseEvent* e) {
    m_cursor = e->pos();
    QRect plot = plotRect();

    if (m_isSelecting) {
        m_dragCurrX = qBound(plot.left(), e->pos().x(), plot.right());
    } else if (m_isPanning) {
        double span = m_panStartViewEnd - m_panStartViewStart;
        double dxNorm = double(e->pos().x() - m_dragStartX) / qMax(1, plot.width());
        m_viewStart = m_panStartViewStart - dxNorm * span;
        m_viewEnd   = m_panStartViewEnd - dxNorm * span;
        clampViewRange();
    }
    update();
}

void SignalScopeWidget::mouseReleaseEvent(QMouseEvent* e) {
    QRect plot = plotRect();
    if (m_isSelecting && e->button() == Qt::LeftButton) {
        m_isSelecting = false;
        int x1 = qMin(m_dragStartX, m_dragCurrX);
        int x2 = qMax(m_dragStartX, m_dragCurrX);
        if (x2 - x1 > 8 && m_data.size() >= 2) {
            double r1 = qBound(0.0, (x1 - plot.left()) / double(plot.width()), 1.0);
            double r2 = qBound(0.0, (x2 - plot.left()) / double(plot.width()), 1.0);
            double span = m_viewEnd - m_viewStart;
            double newStart = m_viewStart + r1 * span;
            double newEnd   = m_viewStart + r2 * span;
            double minSpan = qMin(1.0, 16.0 / m_data.size());
            if (newEnd - newStart >= minSpan) {
                m_viewStart = newStart;
                m_viewEnd   = newEnd;
                clampViewRange();
            }
        }
    } else if (m_isPanning && (e->button() == Qt::RightButton || e->button() == Qt::MiddleButton)) {
        m_isPanning = false;
        unsetCursor();
    }
    update();
}

void SignalScopeWidget::mouseDoubleClickEvent(QMouseEvent* e) {
    if (e->button() == Qt::LeftButton) {
        fullZoom();
    }
}

void SignalScopeWidget::paintEvent(QPaintEvent*) {
    QPainter p(this);
    p.setRenderHint(QPainter::Antialiasing);

    // Градиентный фон карточки осциллографа
    QLinearGradient bgGrad(0, 0, 0, height());
    bgGrad.setColorAt(0.0, QColor("#141E30"));
    bgGrad.setColorAt(1.0, QColor("#0B101D"));
    p.fillRect(rect(), bgGrad);

    p.setPen(QColor("#1E293B"));
    p.drawRoundedRect(rect().adjusted(0, 0, -1, -1), 8, 8);

    const QRect plot = plotRect();

    if (m_data.size() >= 2 && m_readouts > 1) {
        // Чередующийся градиентный фон для разделения кадров R1, R2, R3...
        for (int r = 0; r < m_readouts; ++r) {
            double r0 = double(r) / m_readouts;
            double r1 = double(r + 1) / m_readouts;
            if (r1 < m_viewStart || r0 > m_viewEnd) continue;

            double vis0 = qMax(r0, m_viewStart);
            double vis1 = qMin(r1, m_viewEnd);
            int x0 = plot.left() + int(((vis0 - m_viewStart) / (m_viewEnd - m_viewStart)) * plot.width());
            int x1 = plot.left() + int(((vis1 - m_viewStart) / (m_viewEnd - m_viewStart)) * plot.width());

            QRect frameBand(x0, plot.top(), qMax(1, x1 - x0), plot.height());
            QLinearGradient bandGrad(0, plot.top(), 0, plot.bottom());
            if (r % 2 == 0) {
                bandGrad.setColorAt(0.0, QColor(6, 182, 212, 16));
                bandGrad.setColorAt(1.0, QColor(6, 182, 212, 4));
            } else {
                bandGrad.setColorAt(0.0, QColor(99, 102, 241, 22));
                bandGrad.setColorAt(1.0, QColor(15, 23, 42, 10));
            }
            p.fillRect(frameBand, bandGrad);
        }
    }

    // Горизонтальная сетка АЦП
    p.setPen(QPen(QColor("#1E293B"), 1, Qt::DashLine));
    for (int i = 0; i <= 4; ++i) {
        int y = plot.top() + (plot.height() * i) / 4;
        p.drawLine(plot.left(), y, plot.right(), y);
        p.setPen(QColor("#64748B"));
        uint32_t val = m_maxAdc - (m_maxAdc * i) / 4;
        p.drawText(6, y + 4, QString::number(val));
        p.setPen(QPen(QColor("#1E293B"), 1, Qt::DashLine));
    }

    if (m_data.size() < 2) {
        p.setPen(QColor("#64748B"));
        p.drawText(plot, Qt::AlignCenter, "WAITING FOR DEVICE DATA...");
        return;
    }

    int count = m_data.size();
    int idxStart = qBound(0, int(std::floor(m_viewStart * (count - 1))), count - 2);
    int idxEnd   = qBound(idxStart + 1, int(std::ceil(m_viewEnd * (count - 1))), count - 1);
    int visibleCount = idxEnd - idxStart + 1;

    // Вертикальные разделители и плашки R1, R2, R3...
    if (m_readouts > 1) {
        for (int r = 0; r < m_readouts; ++r) {
            double rNorm = double(r) / m_readouts;
            if (rNorm >= m_viewStart && rNorm <= m_viewEnd) {
                int xPos = plot.left() + int(((rNorm - m_viewStart) / (m_viewEnd - m_viewStart)) * plot.width());
                if (r > 0) {
                    p.setPen(QPen(QColor(56, 189, 248, 90), 1, Qt::DashLine));
                    p.drawLine(xPos, plot.top(), xPos, plot.bottom());
                }
                // Аккуратный бейдж R1, R2...
                QRect badge(xPos + 4, plot.bottom() + 5, 28, 16);
                p.fillRect(badge, (r % 2 == 0) ? QColor(6, 182, 212, 40) : QColor(99, 102, 241, 45));
                p.setPen(QColor("#38BDF8"));
                p.drawText(badge, Qt::AlignCenter, QString("R%1").arg(r + 1));
            }
        }
    }

    // Построение кривой сигнала
    QPainterPath path;
    int step = qMax(1, visibleCount / qMax(1, plot.width() * 2));

    bool first = true;
    for (int i = idxStart; i <= idxEnd; i += step) {
        double normX = double(i - idxStart) / qMax(1, idxEnd - idxStart);
        double x = plot.left() + normX * plot.width();
        double normY = qBound(0.0, double(m_data[i]) / m_maxAdc, 1.0);
        double y = plot.bottom() - normY * plot.height();
        if (first) {
            path.moveTo(x, y);
            first = false;
        } else {
            path.lineTo(x, y);
        }
    }
    if ((idxEnd - idxStart) % step != 0) {
        double normY = qBound(0.0, double(m_data[idxEnd]) / m_maxAdc, 1.0);
        path.lineTo(plot.right(), plot.bottom() - normY * plot.height());
    }

    // Многоступенчатый градиент под кривой
    QPainterPath fillPath = path;
    fillPath.lineTo(plot.right(), plot.bottom());
    fillPath.lineTo(plot.left(), plot.bottom());
    fillPath.closeSubpath();

    QLinearGradient grad(0, plot.top(), 0, plot.bottom());
    grad.setColorAt(0.0, QColor(34, 211, 238, 95));
    grad.setColorAt(0.6, QColor(6, 182, 212, 28));
    grad.setColorAt(1.0, QColor(6, 182, 212, 0));
    p.fillPath(fillPath, grad);

    // Внешнее неоновое свечение линии (Glow) + яркое ядро
    p.setPen(QPen(QColor(6, 182, 212, 55), 5.0, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
    p.drawPath(path);
    p.setPen(QPen(QColor("#22D3EE"), 1.7, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
    p.drawPath(path);

    // Рамка выделения зума (ЛКМ)
    if (m_isSelecting) {
        int x1 = qMin(m_dragStartX, m_dragCurrX);
        int x2 = qMax(m_dragStartX, m_dragCurrX);
        QRect selRect(x1, plot.top(), x2 - x1, plot.height());
        p.fillRect(selRect, QColor(245, 158, 11, 45));
        p.setPen(QPen(QColor("#F59E0B"), 1, Qt::DashLine));
        p.drawRect(selRect);
    }

    // Строка телеметрии сверху
    double zoomFactor = 1.0 / (m_viewEnd - m_viewStart);
    QString zoomStr = QString("ZOOM: %1x  [%2..%3]").arg(zoomFactor, 0, 'f', 1).arg(idxStart).arg(idxEnd);
    p.setPen(zoomFactor > 1.01 ? QColor("#F59E0B") : QColor("#64748B"));
    int zoomTextX = m_btnFullZoom ? (m_btnFullZoom->x() - p.fontMetrics().horizontalAdvance(zoomStr) - 12) : (plot.right() - 160);
    p.drawText(zoomTextX, 21, zoomStr);

    if (plot.contains(m_cursor)) {
        p.setPen(QPen(QColor("#F59E0B"), 1, Qt::DotLine));
        p.drawLine(m_cursor.x(), plot.top(), m_cursor.x(), plot.bottom());
        double rel = qBound(0.0, (m_cursor.x() - plot.left()) / double(plot.width()), 1.0);
        int idx = qBound(idxStart, idxStart + int(std::round(rel * (idxEnd - idxStart))), idxEnd);

        QString info;
        if (m_readouts > 1) {
            int singleLen = qMax(1, count / m_readouts);
            int rIdx = qMin(m_readouts, (idx / singleLen) + 1);
            int localPx = idx % singleLen;
            info = QString("R%1 | PX: %2 (total %3)   ADC: %4")
                    .arg(rIdx).arg(localPx).arg(idx).arg(m_data[idx]);
        } else {
            info = QString("PX: %1   ADC: %2").arg(idx).arg(m_data[idx]);
        }
        p.setPen(QColor("#F8FAFC"));
        p.drawText(plot.left(), 21, info);
    }
}

// ================= HistogramWidget (Auto X/Y) =================
HistogramWidget::HistogramWidget(QWidget* parent) : QWidget(parent) {
    setMinimumHeight(160);
    m_bins.fill(0, 32);
}
void HistogramWidget::setData(const QVector<uint32_t>& data) {
    m_bins.fill(0, 32);
    m_maxCount = 1;
    m_hasData = !data.isEmpty();
    if (!m_hasData) {
        update();
        return;
    }
    m_minVal = data.first();
    m_maxVal = data.first();
    for (uint32_t v : data) {
        if (v < m_minVal) m_minVal = v;
        if (v > m_maxVal) m_maxVal = v;
    }
    uint32_t span = m_maxVal - m_minVal;
    if (span == 0) {
        m_bins[16] = data.size();
        m_maxCount = data.size();
    } else {
        for (uint32_t v : data) {
            int bin = qBound(0, int((uint64_t(v - m_minVal) * 31) / span), 31);
            m_bins[bin]++;
            if (m_bins[bin] > m_maxCount) {
                m_maxCount = m_bins[bin];
            }
        }
    }
    update();
}

void HistogramWidget::paintEvent(QPaintEvent*) {
    QPainter p(this);
    p.setRenderHint(QPainter::Antialiasing);

    QLinearGradient bgGrad(0, 0, 0, height());
    bgGrad.setColorAt(0.0, QColor("#141E30"));
    bgGrad.setColorAt(1.0, QColor("#0B101D"));
    p.fillRect(rect(), bgGrad);

    p.setPen(QColor("#1E293B"));
    p.drawRoundedRect(rect().adjusted(0, 0, -1, -1), 8, 8);

    p.setPen(QColor("#94A3B8"));
    p.drawText(12, 20, "INTENSITY HISTOGRAM (AUTO X/Y)");

    if (!m_hasData) return;

    p.setPen(QColor("#F59E0B"));
    p.drawText(rect().adjusted(12, 6, -12, -6), Qt::AlignTop | Qt::AlignRight,
               QString("PEAK: %1 px").arg(m_maxCount));

    QRect area = rect().adjusted(12, 30, -12, -24);
    double barW = double(area.width()) / m_bins.size();

    for (int i = 0; i < m_bins.size(); ++i) {
        if (m_bins[i] <= 0) continue;
        double h = (double(m_bins[i]) / m_maxCount) * area.height();
        QRectF bar(area.left() + i * barW + 1, area.bottom() - h, qMax(1.0, barW - 2), h);

        QLinearGradient barGrad(0, bar.top(), 0, bar.bottom());
        if (m_bins[i] == m_maxCount) {
            barGrad.setColorAt(0.0, QColor("#FBBF24"));
            barGrad.setColorAt(1.0, QColor("#B45309"));
        } else {
            barGrad.setColorAt(0.0, QColor("#38BDF8"));
            barGrad.setColorAt(1.0, QColor("#0369A1"));
        }
        p.fillRect(bar, barGrad);
    }

    p.setPen(QColor("#64748B"));
    p.drawText(area.left(), rect().bottom() - 7, QString::number(m_minVal));

    uint32_t midVal = m_minVal + (m_maxVal - m_minVal) / 2;
    QString midStr = QString::number(midVal);
    int midW = p.fontMetrics().horizontalAdvance(midStr);
    p.drawText(area.center().x() - midW / 2, rect().bottom() - 7, midStr);

    QString maxStr = QString::number(m_maxVal);
    int maxW = p.fontMetrics().horizontalAdvance(maxStr);
    p.drawText(area.right() - maxW, rect().bottom() - 7, maxStr);
}

// ================= MainWindow =================
MainWindow::MainWindow(QWidget* parent) : QMainWindow(parent) {
    setupUi();
#ifdef Q_OS_WIN
    HWND hwnd = reinterpret_cast<HWND>(winId());
    BOOL useDarkMode = TRUE;
    DwmSetWindowAttribute(hwnd, 20, &useDarkMode, sizeof(useDarkMode));
    DwmSetWindowAttribute(hwnd, 19, &useDarkMode, sizeof(useDarkMode));
    COLORREF captionColor = 0x00190F0B;
    DwmSetWindowAttribute(hwnd, 35, &captionColor, sizeof(captionColor));
#endif
    connect(&m_controller, &DeviceController::frameReady,
            this, &MainWindow::onFrameReceived);
    connect(&m_controller, &DeviceController::statusChanged,
            this, [this](const QString& text, bool err) {
        m_lblStatus->setText(text);
        m_lblStatus->setStyleSheet(err ? "color: #EF4444; font-weight: bold;"
                                       : "color: #10B981; font-weight: bold;");
    });
    if (m_controller.loadAndInitLibrary("CCDUSBDCOM01")) {
        onRefreshDevices();
    }
}

void MainWindow::setupUi() {
    setWindowTitle("Elmins SR SDK - Telemetry Command Center");
    resize(1280, 780);

    auto* central = new QWidget(this);
    auto* rootLayout = new QVBoxLayout(central);
    rootLayout->setContentsMargins(12, 12, 12, 12);
    rootLayout->setSpacing(10);

    auto* headerFrame = new QFrame();
    headerFrame->setObjectName("HeaderPanel");
    auto* headerLayout = new QHBoxLayout(headerFrame);

    m_cmbDevices = new QComboBox();
    m_cmbDevices->setMinimumWidth(280);
    m_cmbDevices->setToolTip("Select active CCD/CMOS device (ID 0..N-1 discovered by CCD_Init)");

    m_btnRefresh = new QPushButton("Refresh");
    m_btnRefresh->setToolTip("Re-scan connected USB devices using CCD_Init");

    m_btnReset = new QPushButton("Camera Reset");
    m_btnReset->setToolTip("Interrupt current acquisition and reset hardware state (CCD_CameraReset)");

    m_lblStatus = new QLabel("Initializing...");
    m_lblStatus->setToolTip("Current driver and acquisition status");

    m_btnStartStop = new QPushButton("START");
    m_btnStartStop->setObjectName("BtnStart");
    m_btnStartStop->setMinimumSize(140, 36);
    m_btnStartStop->setToolTip("Apply parameters and start/stop continuous frame acquisition");

    headerLayout->addWidget(new QLabel("DEVICE:"));
    headerLayout->addWidget(m_cmbDevices);
    headerLayout->addWidget(m_btnRefresh);
    headerLayout->addWidget(m_btnReset);
    headerLayout->addSpacing(12);
    headerLayout->addWidget(m_lblStatus, 1);
    headerLayout->addWidget(m_btnStartStop);
    rootLayout->addWidget(headerFrame);

    auto* bodyLayout = new QHBoxLayout();

    m_leftTabs = new QTabWidget();
    m_leftTabs->setFixedWidth(405);

    // --- TAB 1: PARAMETERS ---
    auto* paramsTab = new QWidget();
    paramsTab->setObjectName("ParamsTab");
    auto* form = new QFormLayout(paramsTab);
    form->setContentsMargins(14, 16, 14, 14);
    form->setSpacing(9);

    m_spnExpTime = new QDoubleSpinBox();
    m_spnExpTime->setObjectName("InputExposure");
    m_spnExpTime->setRange(0.0, 60000.0);
    m_spnExpTime->setSuffix(" ms");
    m_spnExpTime->setToolTip("Integration / exposure time in ms (0 sets hardware minimum returned by CCD_SetExtendParameters)");

    m_spnReadOuts = new QSpinBox();
    m_spnReadOuts->setObjectName("InputAccent");
    m_spnReadOuts->setRange(0, 100);
    m_spnReadOuts->setToolTip("Number of readouts / accumulations (0..100; 0 sets the hardware minimum returned by CCD_SetExtendParameters)");

    m_spnPixelRate = new QSpinBox();
    m_spnPixelRate->setRange(10, 50000);
    m_spnPixelRate->setSuffix(" kHz");
    m_spnPixelRate->setToolTip("ADC pixel readout clock frequency in kHz (nPixelRate, requires DP_CLOCKCONTROL)");

    m_spnPixelsH = new QSpinBox();
    m_spnPixelsH->setRange(1, 16384);
    m_spnPixelsH->setToolTip("Horizontal pixel count / columns of CCD array (nNumPixelsH)");

    m_spnPixelsV = new QSpinBox();
    m_spnPixelsV->setRange(1, 16384);
    m_spnPixelsV->setToolTip("Vertical pixel count / rows of CCD array (nNumPixelsV, 1 for linear sensors)");

    m_spnPreBurn = new QDoubleSpinBox();
    m_spnPreBurn->setRange(0.0, 60.0);
    m_spnPreBurn->setSuffix(" s");
    m_spnPreBurn->setToolTip("Preliminary burning time in seconds before measurement (sPreBurning, requires DP_PREBURNING)");

    m_spnShutter = new QDoubleSpinBox();
    m_spnShutter->setRange(0.0, 1000.0);
    m_spnShutter->setSuffix(" ms");
    m_spnShutter->setToolTip("Electronic shutter time in milliseconds (sShuterTime, requires DP_SHUTER)");

    m_chkSensit = new QCheckBox("High Sensitivity (DP_SENSIT)");
    m_chkSensit->setToolTip("Enable raised sensitivity mode of the CCD sensor (dwSensitivity, requires DP_SENSIT)");

    m_lblDigitCap = new QLabel("-");
    m_lblDigitCap->setObjectName("ReadonlyBadge");
    m_lblDigitCap->setAlignment(Qt::AlignCenter);
    m_lblDigitCap->setToolTip("ADC bit resolution of the detector (dwDigitCapacity)");

    m_lblProps = new QLabel("-");
    m_lblProps->setObjectName("ReadonlyBadge");
    m_lblProps->setAlignment(Qt::AlignCenter);
    m_lblProps->setToolTip("Hardware capability bitmask read from the camera (dwProperty)");

    m_cmbSynchr = new QComboBox();
    m_cmbSynchr->setToolTip("Trigger / synchronization mode filtered by dwProperty flags (dwSynchr)");

    m_cmbDevMode = new QComboBox();
    m_cmbDevMode->setToolTip("Sensor operating mode: Matrix A1/A2 or Spectroscopic strips mode (dwDeviceMode)");

    form->addRow("Exposure (sExposureTime):", m_spnExpTime);
    form->addRow("Readouts (nNumReadOuts):", m_spnReadOuts);
    form->addRow("Sync Mode (dwSynchr):", m_cmbSynchr);
    form->addRow("Device Mode (dwDeviceMode):", m_cmbDevMode);
    form->addRow("Pixel Rate (nPixelRate):", m_spnPixelRate);
    form->addRow("Pixels H (nNumPixelsH):", m_spnPixelsH);
    form->addRow("Pixels V (nNumPixelsV):", m_spnPixelsV);
    form->addRow("Pre-burning (sPreBurning):", m_spnPreBurn);
    form->addRow("Shutter (sShuterTime):", m_spnShutter);
    form->addRow("ADC Resolution:", m_lblDigitCap);
    form->addRow("Properties (dwProperty):", m_lblProps);
    form->addRow(m_chkSensit);

    m_btnApply = new QPushButton("APPLY PARAMETERS");
    m_btnApply->setObjectName("BtnApply");
    m_btnApply->setToolTip("Write current parameters to the device via CCD_SetExtendParameters");
    form->addRow(m_btnApply);

    // --- TAB 2: SPECTRAL STRIPS ---
    auto* stripsTab = new QWidget();
    stripsTab->setObjectName("StripsTab");
    auto* stripsLayout = new QVBoxLayout(stripsTab);
    stripsLayout->setContentsMargins(14, 16, 14, 14);
    stripsLayout->setSpacing(10);


    m_lblStripCount = new QLabel("Active Strips (nStripCount): 0 / 8");
    m_lblStripCount->setStyleSheet("color: #38BDF8; font-weight: bold;");
    m_lblStripCount->setToolTip("Current number of configured spectral strips (max 8)");
    stripsLayout->addWidget(m_lblStripCount);

    m_tblStrips = new QTableWidget(0, 4);
    m_tblStrips->setHorizontalHeaderLabels({"Left", "Top", "Right", "Bottom"});
    m_tblStrips->horizontalHeader()->setSectionResizeMode(QHeaderView::Stretch);
    m_tblStrips->setSelectionBehavior(QAbstractItemView::SelectRows);
    m_tblStrips->setSelectionMode(QAbstractItemView::SingleSelection);
    m_tblStrips->setToolTip("Non-overlapping rectangular regions (rcStrips) for DEVICEMODES spectroscopic binning");
    stripsLayout->addWidget(m_tblStrips, 1);

    auto* stripBtnsRow = new QHBoxLayout();
    m_btnAddStrip = new QPushButton("+ Add");
    m_btnAddStrip->setToolTip("Add a new spectral strip row to the table (up to MAXSTRIPS = 8)");

    m_btnDelStrip = new QPushButton("- Remove");
    m_btnDelStrip->setToolTip("Remove the selected spectral strip row");

    m_btnClearStrips = new QPushButton("Clear");
    m_btnClearStrips->setToolTip("Remove all strips from the table");

    stripBtnsRow->addWidget(m_btnAddStrip);
    stripBtnsRow->addWidget(m_btnDelStrip);
    stripBtnsRow->addWidget(m_btnClearStrips);
    stripsLayout->addLayout(stripBtnsRow);

    m_btnApplyStrips = new QPushButton("APPLY STRIPS (CCD_AddStrip)");
    m_btnApplyStrips->setObjectName("BtnApply");
    m_btnApplyStrips->setToolTip("Upload strip regions to the driver using CCD_ClearStrips and CCD_AddStrip");
    stripsLayout->addWidget(m_btnApplyStrips);

    m_leftTabs->addTab(paramsTab, "1. Parameters");
    m_leftTabs->setTabToolTip(0, "Configure acquisition timing, synchronization, and sensor parameters");
    m_leftTabs->addTab(stripsTab, "2. Spectral Strips");
    m_leftTabs->setTabToolTip(1, "Configure matrix strips for spectroscopic mode (requires DEVICEMODES and DP_MODES1/2)");
    bodyLayout->addWidget(m_leftTabs);


    // Right Panel: Scope + Histogram + Stats
    auto* rightLayout = new QVBoxLayout();
    m_scope = new SignalScopeWidget();
    m_scope->setToolTip("Signal profile: Mouse wheel to zoom, LMB drag to select region, RMB drag to pan, double-click for Full Zoom");
    rightLayout->addWidget(m_scope, 3);

    auto* bottomRow = new QHBoxLayout();
    m_histogram = new HistogramWidget();
    m_histogram->setToolTip("32-bin pixel intensity distribution with automatic X/Y scaling");
    bottomRow->addWidget(m_histogram, 3);

    auto* statsGrid = new QGridLayout();
    statsGrid->setSpacing(10);
    auto makeStatCard = [](const QString& title, const QString& objName, const QString& tip, QLabel*& valLabel) {
        auto* card = new QFrame();
        card->setObjectName(objName);
        card->setToolTip(tip);

        auto* l = new QVBoxLayout(card);
        l->setContentsMargins(10, 12, 10, 12);
        l->setSpacing(6);
        l->setAlignment(Qt::AlignCenter);

        auto* t = new QLabel(title);
        t->setObjectName("StatTitle");
        t->setAlignment(Qt::AlignCenter);

        valLabel = new QLabel("0");
        valLabel->setObjectName("StatValue");
        valLabel->setAlignment(Qt::AlignCenter);

        l->addWidget(t);
        l->addWidget(valLabel);
        return card;
    };

    statsGrid->addWidget(makeStatCard("MINIMUM (MIN)", "StatCardMin", "Minimum ADC value across all pixels in the current frame", m_valMin), 0, 0);
    statsGrid->addWidget(makeStatCard("MAXIMUM (MAX)", "StatCardMax", "Maximum ADC value across all pixels in the current frame", m_valMax), 0, 1);
    statsGrid->addWidget(makeStatCard("AVERAGE (MEAN)", "StatCardMean", "Arithmetic mean of pixel intensities in the current frame", m_valMean), 1, 0);
    statsGrid->addWidget(makeStatCard("STD DEV (RMS)", "StatCardRms", "Root-mean-square deviation (noise/spread) of pixel values", m_valRms), 1, 1);

    statsGrid->addWidget(makeStatCard("MINIMUM (MIN)", "StatCardMin", "Minimum ADC value across all pixels in the current frame", m_valMin), 0, 0);
    statsGrid->addWidget(makeStatCard("MAXIMUM (MAX)", "StatCardMax", "Maximum ADC value across all pixels in the current frame", m_valMax), 0, 1);
    statsGrid->addWidget(makeStatCard("AVERAGE (MEAN)", "StatCardMean", "Arithmetic mean of pixel intensities in the current frame", m_valMean), 1, 0);
    statsGrid->addWidget(makeStatCard("STD DEV (RMS)", "StatCardRms", "Root-mean-square deviation (noise/spread) of pixel values", m_valRms), 1, 1);


    bottomRow->addLayout(statsGrid, 2);
    rightLayout->addLayout(bottomRow, 2);
    bodyLayout->addLayout(rightLayout, 1);

    rootLayout->addLayout(bodyLayout, 1);
    setCentralWidget(central);

    connect(m_btnRefresh, &QPushButton::clicked, this, &MainWindow::onRefreshDevices);
    connect(m_btnReset, &QPushButton::clicked, this, &MainWindow::onResetCameraClicked);
    connect(m_cmbDevices, SIGNAL(currentIndexChanged(int)), this, SLOT(onDeviceSelected(int)));
    connect(m_cmbDevMode, SIGNAL(currentIndexChanged(int)), this, SLOT(onDeviceModeChanged(int)));
    connect(m_btnApply, &QPushButton::clicked, this, &MainWindow::onApplyParamsClicked);
    connect(m_btnStartStop, &QPushButton::clicked, this, &MainWindow::onStartStopClicked);

    connect(m_btnAddStrip, &QPushButton::clicked, this, &MainWindow::onAddStripClicked);
    connect(m_btnDelStrip, &QPushButton::clicked, this, &MainWindow::onDeleteStripClicked);
    connect(m_btnClearStrips, &QPushButton::clicked, this, &MainWindow::onClearStripsClicked);
    connect(m_btnApplyStrips, &QPushButton::clicked, this, &MainWindow::onApplyStripsClicked);
}

void MainWindow::updateStartStopButton(bool running) {
    if (running) {
        m_btnStartStop->setText("STOP");
        m_btnStartStop->setObjectName("BtnStop");
    } else {
        m_btnStartStop->setText("START");
        m_btnStartStop->setObjectName("BtnStart");
    }
    m_btnStartStop->style()->unpolish(m_btnStartStop);
    m_btnStartStop->style()->polish(m_btnStartStop);
}
void MainWindow::applyDeviceCapabilities(uint32_t props) {
    m_cmbSynchr->blockSignals(true);
    m_cmbSynchr->clear();
    m_cmbSynchr->addItem("SYNCHR_NONE", SYNCHR_NONE);
    if (props & DP_SYNCHR_CONTR)     m_cmbSynchr->addItem("SYNCHR_CONTR", SYNCHR_CONTR);
    if (props & DP_SYNCHR_CONTR_FRS) m_cmbSynchr->addItem("SYNCHR_CONTR_FRS", SYNCHR_CONTR_FRS);
    if (props & DP_SYNCHR_CONTR_NEG) m_cmbSynchr->addItem("SYNCHR_CONTR_NEG", SYNCHR_CONTR_NEG);
    if (props & DP_SYNCHR_EXT)       m_cmbSynchr->addItem("SYNCHR_EXT", SYNCHR_EXT);
    if (props & DP_SYNCHR_EXT_FRS)   m_cmbSynchr->addItem("SYNCHR_EXT_FRS", SYNCHR_EXT_FRS);
    m_cmbSynchr->blockSignals(false);
    m_cmbDevMode->blockSignals(true);
    m_cmbDevMode->clear();
    m_cmbDevMode->addItem("DEVICEMODEA1 (Matrix 1)", DEVICEMODEA1);
    if (props & DP_MODEA2) {
        m_cmbDevMode->addItem("DEVICEMODEA2 (Matrix 2)", DEVICEMODEA2);
    }
    if (props & (DP_MODES1 | DP_MODES2)) {
        m_cmbDevMode->addItem("DEVICEMODES (Spectro)", DEVICEMODES);
    }
    m_cmbDevMode->blockSignals(false);
    m_chkSensit->setEnabled((props & (DP_SENSIT | DP_SENSIT2)) != 0);
    m_spnPreBurn->setEnabled((props & DP_PREBURNING) != 0);
    m_spnShutter->setEnabled((props & DP_SHUTER) != 0);
    m_spnPixelRate->setEnabled((props & DP_CLOCKCONTROL) != 0);
    bool hasSpectroStrips = (props & (DP_MODES1 | DP_MODES2)) != 0;
    m_leftTabs->setTabEnabled(1, hasSpectroStrips);
}
void MainWindow::onRefreshDevices() {
    m_cmbDevices->blockSignals(true);
    m_cmbDevices->clear();
    const auto devices = m_controller.scanConnectedDevices();
    for (const auto& dev : devices) {
        QString label = QString("ID %1 | %2 (S/N: %3)").arg(dev.id).arg(dev.sensorName, dev.serial);
        m_cmbDevices->addItem(label, dev.id);
    }
    m_cmbDevices->blockSignals(false);
    if (!devices.isEmpty()) {
        onDeviceSelected(0);
    } else {
        m_lblStatus->setText("No devices found (CCD_Init count = 0)");
    }
}
void MainWindow::onDeviceSelected(int index) {
    if (index < 0) return;
    int32_t id = m_cmbDevices->itemData(index).toInt();
    if (m_controller.selectDevice(id, m_currentParams)) {
        updateStartStopButton(false);
        applyDeviceCapabilities(m_currentParams.dwProperty);
        loadParamsToUi(m_currentParams);
        loadStripsToTable(m_currentParams);
        m_scope->fullZoom();
    }
}
void MainWindow::onResetCameraClicked() {
    if (m_controller.resetCamera()) {
        updateStartStopButton(false);
    }
}
void MainWindow::onDeviceModeChanged(int index) {
    if (index < 0) return;
    uint32_t mode = m_cmbDevMode->itemData(index).toUInt();
    bool isSpectroActive = (mode == DEVICEMODES) && ((m_currentParams.dwProperty & (DP_MODES1 | DP_MODES2)) != 0);
    m_leftTabs->setTabEnabled(1, isSpectroActive);
}
void MainWindow::loadParamsToUi(const TCCDUSBExtendParams& p) {
    m_spnExpTime->setValue(p.sExposureTime);
    m_spnReadOuts->setValue(p.nNumReadOuts);
    m_spnPixelRate->setValue(p.nPixelRate);
    m_spnPixelsH->setValue(p.nNumPixelsH);
    m_spnPixelsV->setValue(p.nNumPixelsV);
    m_spnPreBurn->setValue(p.sPreBurning);
    m_spnShutter->setValue(p.sShuterTime);
    m_chkSensit->setChecked(p.dwSensitivity != 0);
    m_lblDigitCap->setText(QString("%1 bit").arg(p.dwDigitCapacity));
    m_lblProps->setText(QString("0x%1").arg(p.dwProperty, 8, 16, QChar('0')).toUpper());
    int synIdx = m_cmbSynchr->findData(p.dwSynchr);
    if (synIdx >= 0) m_cmbSynchr->setCurrentIndex(synIdx);
    int modeIdx = m_cmbDevMode->findData(p.dwDeviceMode);
    if (modeIdx >= 0) m_cmbDevMode->setCurrentIndex(modeIdx);
    onDeviceModeChanged(m_cmbDevMode->currentIndex());
}
void MainWindow::loadStripsToTable(const TCCDUSBExtendParams& p) {
    int count = qBound(0, p.nStripCount, MAXSTRIPS);
    m_tblStrips->setRowCount(0);
    for (int i = 0; i < count; ++i) {
        int row = m_tblStrips->rowCount();
        m_tblStrips->insertRow(row);
        m_tblStrips->setItem(row, 0, new QTableWidgetItem(QString::number(p.rcStrips[i].left)));
        m_tblStrips->setItem(row, 1, new QTableWidgetItem(QString::number(p.rcStrips[i].top)));
        m_tblStrips->setItem(row, 2, new QTableWidgetItem(QString::number(p.rcStrips[i].right)));
        m_tblStrips->setItem(row, 3, new QTableWidgetItem(QString::number(p.rcStrips[i].bottom)));
    }
    m_lblStripCount->setText(QString("Active Strips (nStripCount): %1 / %2").arg(count).arg(MAXSTRIPS));
    m_btnAddStrip->setEnabled(count < MAXSTRIPS);
}
void MainWindow::onAddStripClicked() {
    int row = m_tblStrips->rowCount();
    if (row >= MAXSTRIPS) return;
    int top = row * 12;
    int bottom = top + 10;
    int right = qMax(1, m_currentParams.nNumPixelsH - 1);
    m_tblStrips->insertRow(row);
    m_tblStrips->setItem(row, 0, new QTableWidgetItem("0"));
    m_tblStrips->setItem(row, 1, new QTableWidgetItem(QString::number(top)));
    m_tblStrips->setItem(row, 2, new QTableWidgetItem(QString::number(right)));
    m_tblStrips->setItem(row, 3, new QTableWidgetItem(QString::number(bottom)));
    int newCount = m_tblStrips->rowCount();
    m_lblStripCount->setText(QString("Active Strips (nStripCount): %1 / %2").arg(newCount).arg(MAXSTRIPS));
    m_btnAddStrip->setEnabled(newCount < MAXSTRIPS);
}
void MainWindow::onDeleteStripClicked() {
    int row = m_tblStrips->currentRow();
    if (row < 0) row = m_tblStrips->rowCount() - 1;
    if (row >= 0) {
        m_tblStrips->removeRow(row);
        int newCount = m_tblStrips->rowCount();
        m_lblStripCount->setText(QString("Active Strips (nStripCount): %1 / %2").arg(newCount).arg(MAXSTRIPS));
        m_btnAddStrip->setEnabled(newCount < MAXSTRIPS);
    }
}
void MainWindow::onClearStripsClicked() {
    m_tblStrips->setRowCount(0);
    m_lblStripCount->setText(QString("Active Strips (nStripCount): 0 / %1").arg(MAXSTRIPS));
    m_btnAddStrip->setEnabled(true);
}
void MainWindow::onApplyStripsClicked() {
    QVector<CcdRect> strips;
    int rows = qMin(m_tblStrips->rowCount(), MAXSTRIPS);
    for (int i = 0; i < rows; ++i) {
        CcdRect r{};
        r.left   = m_tblStrips->item(i, 0) ? m_tblStrips->item(i, 0)->text().toInt() : 0;
        r.top    = m_tblStrips->item(i, 1) ? m_tblStrips->item(i, 1)->text().toInt() : 0;
        r.right  = m_tblStrips->item(i, 2) ? m_tblStrips->item(i, 2)->text().toInt() : 0;
        r.bottom = m_tblStrips->item(i, 3) ? m_tblStrips->item(i, 3)->text().toInt() : 0;
        strips.append(r);
    }
    if (m_controller.applyStrips(strips, m_currentParams)) {
        loadParamsToUi(m_currentParams);
        loadStripsToTable(m_currentParams);
    }
}
TCCDUSBExtendParams MainWindow::collectParamsFromUi() const {
    TCCDUSBExtendParams p = m_currentParams;
    p.sExposureTime = float(m_spnExpTime->value());
    p.nNumReadOuts  = m_spnReadOuts->value();
    p.nPixelRate    = m_spnPixelRate->value();
    p.nNumPixelsH   = m_spnPixelsH->value();
    p.nNumPixelsV   = m_spnPixelsV->value();
    p.sPreBurning   = float(m_spnPreBurn->value());
    p.sShuterTime   = float(m_spnShutter->value());
    p.dwSensitivity = m_chkSensit->isChecked() ? 1 : 0;
    p.dwSynchr      = m_cmbSynchr->currentData().toUInt();
    p.dwDeviceMode  = m_cmbDevMode->currentData().toUInt();
    return p;
}
void MainWindow::onApplyParamsClicked() {
    m_currentParams = collectParamsFromUi();
    if (m_controller.applyParameters(m_currentParams)) {
        loadParamsToUi(m_currentParams);
        loadStripsToTable(m_currentParams);
    }
}
void MainWindow::onStartStopClicked() {
    if (!m_controller.isRunning()) {
        onApplyParamsClicked();
        if (m_controller.startAcquisition()) {
            updateStartStopButton(true);
        }
    } else {
        m_controller.stopAcquisition();
        updateStartStopButton(false);
    }
}
void MainWindow::onFrameReceived(const QVector<uint32_t>& data, int width, int height) {
    if (data.isEmpty()) return;
    int safeW = qMax(1, width);
    int safeH = qMax(1, height);
    int frameSize = safeW * safeH;
    int readouts = qMax(1, data.size() / frameSize);
    QVector<uint32_t> profile;
    if (safeH <= 1) {
        profile = data;
    } else {
        for (int r = 0; r < readouts; ++r) {
            profile += data.mid(r * frameSize, safeW);
        }
    }
    uint32_t maxAdc = (m_currentParams.dwDigitCapacity > 0 && m_currentParams.dwDigitCapacity < 31)
            ? ((1u << m_currentParams.dwDigitCapacity) - 1) : 65535;
    m_scope->setData(profile, maxAdc, readouts);
    m_histogram->setData(data);
    uint32_t minV = data.first(), maxV = data.first();
    double sum = 0.0;
    for (uint32_t v : data) {
        if (v < minV) minV = v;
        if (v > maxV) maxV = v;
        sum += v;
    }
    double mean = sum / data.size();
    double sqDiff = 0.0;
    for (uint32_t v : data) {
        double d = v - mean;
        sqDiff += d * d;
    }
    double rms = std::sqrt(sqDiff / data.size());
    m_valMin->setText(QString::number(minV));
    m_valMax->setText(QString::number(maxV));
    m_valMean->setText(QString::number(mean, 'f', 1));
    m_valRms->setText(QString::number(rms, 'f', 2));
}
