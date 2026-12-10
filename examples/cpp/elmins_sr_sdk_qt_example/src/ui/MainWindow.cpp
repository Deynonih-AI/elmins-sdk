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
#include <cmath>

// В начале src/ui/MainWindow.cpp:

SignalScopeWidget::SignalScopeWidget(QWidget* parent) : QWidget(parent) {
    setMinimumHeight(260);
    setMouseTracking(true);
}

void SignalScopeWidget::mouseMoveEvent(QMouseEvent* e) {
    m_cursor = e->pos();
    update();
}

void SignalScopeWidget::setData(const QVector<uint32_t>& data, uint32_t maxAdc, int readouts) {
    m_data = data;
    m_maxAdc = qMax<uint32_t>(1, maxAdc);
    m_readouts = qMax(1, readouts);
    update();
}

void SignalScopeWidget::paintEvent(QPaintEvent*) {
    QPainter p(this);
    p.setRenderHint(QPainter::Antialiasing);

    p.fillRect(rect(), QColor("#111827"));
    p.setPen(QColor("#1F2937"));
    p.drawRoundedRect(rect().adjusted(0, 0, -1, -1), 8, 8);

    const QRect plot = rect().adjusted(52, 20, -20, -28);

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

    // Вертикальные разделители между Readouts (R1, R2, ...)
    if (m_readouts > 1) {
        for (int r = 0; r < m_readouts; ++r) {
            int xStart = plot.left() + (plot.width() * r) / m_readouts;
            if (r > 0) {
                p.setPen(QPen(QColor("#334155"), 1, Qt::DashLine));
                p.drawLine(xStart, plot.top(), xStart, plot.bottom());
            }
            p.setPen(QColor("#38BDF8"));
            p.drawText(xStart + 6, plot.bottom() + 18, QString("R%1").arg(r + 1));
        }
    }

    // Оптимизированная отрисовка кривой (прореживание до ширины экрана при большом числе точек)
    QPainterPath path;
    int count = m_data.size();
    int step = qMax(1, count / qMax(1, plot.width() * 2));

    bool first = true;
    for (int i = 0; i < count; i += step) {
        double x = plot.left() + (double(i) / (count - 1)) * plot.width();
        double normY = qBound(0.0, double(m_data[i]) / m_maxAdc, 1.0);
        double y = plot.bottom() - normY * plot.height();
        if (first) {
            path.moveTo(x, y);
            first = false;
        } else {
            path.lineTo(x, y);
        }
    }

    QPainterPath fillPath = path;
    fillPath.lineTo(plot.right(), plot.bottom());
    fillPath.lineTo(plot.left(), plot.bottom());
    fillPath.closeSubpath();

    QLinearGradient grad(0, plot.top(), 0, plot.bottom());
    grad.setColorAt(0.0, QColor(6, 182, 212, 80));
    grad.setColorAt(1.0, QColor(6, 182, 212, 0));
    p.fillPath(fillPath, grad);

    p.setPen(QPen(QColor("#06B6D4"), 1.6));
    p.drawPath(path);

    // Перекрестие курсора с отображением Readout и локального пикселя
    if (plot.contains(m_cursor)) {
        p.setPen(QPen(QColor("#F59E0B"), 1, Qt::DotLine));
        p.drawLine(m_cursor.x(), plot.top(), m_cursor.x(), plot.bottom());
        int idx = qBound(0, int(((m_cursor.x() - plot.left()) / double(plot.width())) * (count - 1)), count - 1);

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
        p.drawText(plot.left() + 8, plot.top() + 16, info);
    }
}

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

    // 1. Автомасштаб по оси X: находим реальный [minVal, maxVal] текущего кадра
    m_minVal = data.first();
    m_maxVal = data.first();
    for (uint32_t v : data) {
        if (v < m_minVal) m_minVal = v;
        if (v > m_maxVal) m_maxVal = v;
    }

    uint32_t span = m_maxVal - m_minVal;
    if (span == 0) {
        // Все пиксели имеют одинаковое значение — помещаем всё в центральный бин
        m_bins[16] = data.size();
        m_maxCount = data.size();
    } else {
        // 2. Распределяем значения по 32 бинам и находим m_maxCount для автомасштаба по оси Y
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

    p.fillRect(rect(), QColor("#111827"));
    p.setPen(QColor("#1F2937"));
    p.drawRoundedRect(rect().adjusted(0, 0, -1, -1), 8, 8);

    p.setPen(QColor("#94A3B8"));
    p.drawText(12, 20, "INTENSITY HISTOGRAM (AUTO X/Y)");

    if (!m_hasData) return;

    // Отображаем пиковое количество отсчётов (масштаб Y) в правом верхнем углу
    p.setPen(QColor("#F59E0B"));
    p.drawText(rect().adjusted(12, 6, -12, -6), Qt::AlignTop | Qt::AlignRight,
               QString("PEAK: %1 px").arg(m_maxCount));

    // Область построения столбцов (оставляем место снизу под подписи оси X)
    QRect area = rect().adjusted(12, 30, -12, -24);
    double barW = double(area.width()) / m_bins.size();

    for (int i = 0; i < m_bins.size(); ++i) {
        if (m_bins[i] <= 0) continue;
        double h = (double(m_bins[i]) / m_maxCount) * area.height();
        QRectF bar(area.left() + i * barW + 1, area.bottom() - h, qMax(1.0, barW - 2), h);
        QColor color = (m_bins[i] == m_maxCount) ? QColor("#F59E0B") : QColor("#0EA5E9");
        p.fillRect(bar, color);
    }

    // Подписи границ оси X (Min, Mid, Max текущего кадра)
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
    m_btnRefresh = new QPushButton("Refresh");
    m_lblStatus  = new QLabel("Initializing...");
    m_btnStartStop = new QPushButton("START");
    m_btnStartStop->setObjectName("BtnStart");
    m_btnStartStop->setMinimumSize(140, 36);

    headerLayout->addWidget(new QLabel("DEVICE:"));
    headerLayout->addWidget(m_cmbDevices);
    headerLayout->addWidget(m_btnRefresh);
    headerLayout->addSpacing(16);
    headerLayout->addWidget(m_lblStatus, 1);
    headerLayout->addWidget(m_btnStartStop);
    rootLayout->addWidget(headerFrame);

    auto* bodyLayout = new QHBoxLayout();

    m_leftTabs = new QTabWidget();
    m_leftTabs->setFixedWidth(405);

    // --- TAB 1: PARAMETERS ---
    auto* paramsTab = new QWidget();
    auto* form = new QFormLayout(paramsTab);
    form->setContentsMargins(12, 14, 12, 12);
    form->setSpacing(9);

    m_spnExpTime   = new QDoubleSpinBox(); m_spnExpTime->setRange(0.01, 60000.0); m_spnExpTime->setSuffix(" ms");
    m_spnReadOuts  = new QSpinBox();       m_spnReadOuts->setRange(1, 10000);
    m_spnPixelRate = new QSpinBox();       m_spnPixelRate->setRange(10, 50000); m_spnPixelRate->setSuffix(" kHz");
    m_spnPixelsH   = new QSpinBox();       m_spnPixelsH->setRange(1, 16384);
    m_spnPixelsV   = new QSpinBox();       m_spnPixelsV->setRange(1, 16384);
    m_spnPreBurn   = new QDoubleSpinBox(); m_spnPreBurn->setRange(0.0, 60.0); m_spnPreBurn->setSuffix(" s");
    m_spnShutter   = new QDoubleSpinBox(); m_spnShutter->setRange(0.0, 1000.0); m_spnShutter->setSuffix(" ms");
    m_chkSensit    = new QCheckBox("High Sensitivity (DP_SENSIT)");
    m_lblDigitCap  = new QLabel("-");
    m_lblProps     = new QLabel("-");
    m_cmbSynchr    = new QComboBox();
    m_cmbDevMode   = new QComboBox();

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
    form->addRow(m_btnApply);

    // --- TAB 2: SPECTRAL STRIPS ---
    auto* stripsTab = new QWidget();
    auto* stripsLayout = new QVBoxLayout(stripsTab);
    stripsLayout->setContentsMargins(12, 14, 12, 12);
    stripsLayout->setSpacing(10);

    m_lblStripCount = new QLabel("Active Strips (nStripCount): 0 / 8");
    m_lblStripCount->setStyleSheet("color: #38BDF8; font-weight: bold;");
    stripsLayout->addWidget(m_lblStripCount);

    m_tblStrips = new QTableWidget(0, 4);
    m_tblStrips->setHorizontalHeaderLabels({"Left", "Top", "Right", "Bottom"});
    m_tblStrips->horizontalHeader()->setSectionResizeMode(QHeaderView::Stretch);
    m_tblStrips->setSelectionBehavior(QAbstractItemView::SelectRows);
    m_tblStrips->setSelectionMode(QAbstractItemView::SingleSelection);
    stripsLayout->addWidget(m_tblStrips, 1);

    auto* stripBtnsRow = new QHBoxLayout();
    m_btnAddStrip    = new QPushButton("+ Add");
    m_btnDelStrip    = new QPushButton("- Remove");
    m_btnClearStrips = new QPushButton("Clear");
    stripBtnsRow->addWidget(m_btnAddStrip);
    stripBtnsRow->addWidget(m_btnDelStrip);
    stripBtnsRow->addWidget(m_btnClearStrips);
    stripsLayout->addLayout(stripBtnsRow);

    m_btnApplyStrips = new QPushButton("APPLY STRIPS (CCD_AddStrip)");
    m_btnApplyStrips->setObjectName("BtnApply");
    stripsLayout->addWidget(m_btnApplyStrips);

    m_leftTabs->addTab(paramsTab, "1. Parameters");
    m_leftTabs->addTab(stripsTab, "2. Spectral Strips");
    bodyLayout->addWidget(m_leftTabs);

    // Right Panel: Scope + Histogram + Stats
    auto* rightLayout = new QVBoxLayout();
    m_scope = new SignalScopeWidget();
    rightLayout->addWidget(m_scope, 3);

    auto* bottomRow = new QHBoxLayout();
    m_histogram = new HistogramWidget();
    bottomRow->addWidget(m_histogram, 3);

    auto* statsGrid = new QGridLayout();
    auto makeStatCard = [](const QString& title, QLabel*& valLabel) {
        auto* card = new QFrame();
        card->setObjectName("StatCard");
        auto* l = new QVBoxLayout(card);
        auto* t = new QLabel(title);
        t->setObjectName("StatTitle");
        valLabel = new QLabel("0");
        valLabel->setObjectName("StatValue");
        l->addWidget(t);
        l->addWidget(valLabel);
        return card;
    };
    statsGrid->addWidget(makeStatCard("MINIMUM (MIN)", m_valMin), 0, 0);
    statsGrid->addWidget(makeStatCard("MAXIMUM (MAX)", m_valMax), 0, 1);
    statsGrid->addWidget(makeStatCard("AVERAGE (MEAN)", m_valMean), 1, 0);
    statsGrid->addWidget(makeStatCard("STD DEV (RMS)", m_valRms), 1, 1);
    bottomRow->addLayout(statsGrid, 2);
    rightLayout->addLayout(bottomRow, 2);
    bodyLayout->addLayout(rightLayout, 1);
    rootLayout->addLayout(bodyLayout, 1);
    setCentralWidget(central);
    connect(m_btnRefresh, &QPushButton::clicked, this, &MainWindow::onRefreshDevices);
    connect(m_cmbDevices, SIGNAL(currentIndexChanged(int)), this, SLOT(onDeviceSelected(int)));
    connect(m_cmbDevMode, SIGNAL(currentIndexChanged(int)), this, SLOT(onDeviceModeChanged(int)));
    connect(m_btnApply, &QPushButton::clicked, this, &MainWindow::onApplyParamsClicked);
    connect(m_btnStartStop, &QPushButton::clicked, this, &MainWindow::onStartStopClicked);
    connect(m_btnAddStrip, &QPushButton::clicked, this, &MainWindow::onAddStripClicked);
    connect(m_btnDelStrip, &QPushButton::clicked, this, &MainWindow::onDeleteStripClicked);
    connect(m_btnClearStrips, &QPushButton::clicked, this, &MainWindow::onClearStripsClicked);
    connect(m_btnApplyStrips, &QPushButton::clicked, this, &MainWindow::onApplyStripsClicked);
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
    m_spnShutter->setEnabled((props & (DP_SHUTER | DP_SHUTTER2 | DP_SHUTTER3)) != 0);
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
        m_lblStatus->setText("No devices found (CCD_HitTest = FALSE)");
    }
}
void MainWindow::onDeviceSelected(int index) {
    if (index < 0) return;
    int32_t id = m_cmbDevices->itemData(index).toInt();
    if (m_controller.selectDevice(id, m_currentParams)) {
        applyDeviceCapabilities(m_currentParams.dwProperty);
        loadParamsToUi(m_currentParams);
        loadStripsToTable(m_currentParams);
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
            m_btnStartStop->setText("STOP");
            m_btnStartStop->setObjectName("BtnStop");
            m_btnStartStop->style()->unpolish(m_btnStartStop);
            m_btnStartStop->style()->polish(m_btnStartStop);
        }
    } else {
        m_controller.stopAcquisition();
        m_btnStartStop->setText("START");
        m_btnStartStop->setObjectName("BtnStart");
        m_btnStartStop->style()->unpolish(m_btnStartStop);
        m_btnStartStop->style()->polish(m_btnStartStop);
    }
}

void MainWindow::onFrameReceived(const QVector<uint32_t>& data, int width, int height) {
    if (data.isEmpty()) return;

    int safeW = qMax(1, width);
    int safeH = qMax(1, height);
    int frameSize = safeW * safeH;
    int readouts = qMax(1, data.size() / frameSize);

    // Для линейки (height <= 1) выводим весь буфер (width * readouts) подряд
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

