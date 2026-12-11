#pragma once
#include <QMainWindow>
#include <QComboBox>
#include <QPushButton>
#include <QDoubleSpinBox>
#include <QSpinBox>
#include <QCheckBox>
#include <QLabel>
#include <QTabWidget>
#include <QTableWidget>
#include "core/DeviceController.h"

class SignalScopeWidget : public QWidget {
    Q_OBJECT
public:
    explicit SignalScopeWidget(QWidget* parent = nullptr);
    void setData(const QVector<uint32_t>& data, uint32_t maxAdc, int readouts = 1);

public slots:
    void fullZoom();

protected:
    void paintEvent(QPaintEvent*) override;
    void resizeEvent(QResizeEvent* e) override;
    void wheelEvent(QWheelEvent* e) override;
    void mousePressEvent(QMouseEvent* e) override;
    void mouseMoveEvent(QMouseEvent* e) override;
    void mouseReleaseEvent(QMouseEvent* e) override;
    void mouseDoubleClickEvent(QMouseEvent* e) override;

private:
    QRect plotRect() const;
    void clampViewRange();

    QVector<uint32_t> m_data;
    uint32_t m_maxAdc = 65535;
    int m_readouts = 1;

    // Normalized horizontal zoom range [0.0 .. 1.0]
    double m_viewStart = 0.0;
    double m_viewEnd   = 1.0;

    QPoint m_cursor{-1, -1};
    bool   m_isSelecting = false;
    bool   m_isPanning   = false;
    int    m_dragStartX  = 0;
    int    m_dragCurrX   = 0;
    double m_panStartViewStart = 0.0;
    double m_panStartViewEnd   = 1.0;

    QPushButton* m_btnFullZoom = nullptr;
};

class HistogramWidget : public QWidget {
    Q_OBJECT
public:
    explicit HistogramWidget(QWidget* parent = nullptr);
    void setData(const QVector<uint32_t>& data);
protected:
    void paintEvent(QPaintEvent*) override;
private:
    QVector<int> m_bins;
    int m_maxCount = 1;
    uint32_t m_minVal = 0;
    uint32_t m_maxVal = 0;
    bool m_hasData = false;
};

class MainWindow : public QMainWindow {
    Q_OBJECT
public:
    explicit MainWindow(QWidget* parent = nullptr);

private slots:
    void onRefreshDevices();
    void onDeviceSelected(int index);
    void onResetCameraClicked();
    void onStartStopClicked();
    void onApplyParamsClicked();
    void onDeviceModeChanged(int index);
    void onAddStripClicked();
    void onDeleteStripClicked();
    void onClearStripsClicked();
    void onApplyStripsClicked();
    void onFrameReceived(const QVector<uint32_t>& data, int width, int height);

private:
    void setupUi();
    void updateStartStopButton(bool running);
    void applyDeviceCapabilities(uint32_t props);
    void loadParamsToUi(const TCCDUSBExtendParams& p);
    void loadStripsToTable(const TCCDUSBExtendParams& p);
    TCCDUSBExtendParams collectParamsFromUi() const;

    DeviceController m_controller;
    TCCDUSBExtendParams m_currentParams{};

    QComboBox*   m_cmbDevices = nullptr;
    QPushButton* m_btnRefresh = nullptr;
    QPushButton* m_btnReset   = nullptr;
    QPushButton* m_btnStartStop = nullptr;
    QLabel*      m_lblStatus = nullptr;

    QTabWidget*     m_leftTabs = nullptr;

    QSpinBox*       m_spnPixelRate = nullptr;
    QSpinBox*       m_spnPixelsH = nullptr;
    QSpinBox*       m_spnPixelsV = nullptr;
    QSpinBox*       m_spnReadOuts = nullptr;
    QDoubleSpinBox* m_spnExpTime = nullptr;
    QDoubleSpinBox* m_spnPreBurn = nullptr;
    QDoubleSpinBox* m_spnShutter = nullptr;
    QComboBox*      m_cmbSynchr = nullptr;
    QComboBox*      m_cmbDevMode = nullptr;
    QCheckBox*      m_chkSensit = nullptr;
    QLabel*         m_lblDigitCap = nullptr;
    QLabel*         m_lblProps = nullptr;
    QPushButton*    m_btnApply = nullptr;

    QLabel*       m_lblStripCount = nullptr;
    QTableWidget* m_tblStrips = nullptr;
    QPushButton*  m_btnAddStrip = nullptr;
    QPushButton*  m_btnDelStrip = nullptr;
    QPushButton*  m_btnClearStrips = nullptr;
    QPushButton*  m_btnApplyStrips = nullptr;

    SignalScopeWidget* m_scope = nullptr;
    HistogramWidget*   m_histogram = nullptr;
    QLabel* m_valMin  = nullptr;
    QLabel* m_valMax  = nullptr;
    QLabel* m_valMean = nullptr;
    QLabel* m_valRms  = nullptr;
};
