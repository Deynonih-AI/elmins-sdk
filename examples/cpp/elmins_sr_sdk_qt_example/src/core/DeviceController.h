#pragma once
#include <QObject>
#include <QLibrary>
#include <QTimer>
#include <QVector>
#include "ccd_api.h"

struct DeviceInfo {
    int32_t id;
    QString serial;
    QString sensorName;
};

class DeviceController : public QObject {
    Q_OBJECT
public:
    explicit DeviceController(QObject* parent = nullptr);
    ~DeviceController();

    bool loadAndInitLibrary(const QString& libBaseName = "CCDUSBDCOM01");
    QVector<DeviceInfo> scanConnectedDevices();
    bool selectDevice(int32_t id, TCCDUSBExtendParams& outParams);
    bool applyParameters(TCCDUSBExtendParams& inOutParams);
    bool applyStrips(const QVector<CcdRect>& strips, TCCDUSBExtendParams& outUpdatedParams);
    bool startAcquisition();
    void stopAcquisition();
    bool resetCamera();

    int32_t currentDeviceId() const { return m_currentId; }
    int32_t deviceCount() const { return m_deviceCount; }
    bool isRunning() const { return m_isRunning; }

signals:
    void frameReady(const QVector<uint32_t>& data, int width, int height);
    void statusChanged(const QString& statusText, bool isError = false);

private slots:
    void onPollTimer();

private:
    QLibrary m_lib;
    QTimer   m_pollTimer;
    int32_t  m_deviceCount = 0;
    int32_t  m_currentId = -1;
    bool     m_isRunning = false;

    TCCDUSBExtendParams m_activeParams{};
    QVector<uint32_t>   m_frameBuffer;

    FnCCD_Init                pCCD_Init = nullptr;
    FnCCD_HitTest             pCCD_HitTest = nullptr;
    FnCCD_CameraReset         pCCD_CameraReset = nullptr;
    FnCCD_GetExtendParameters pCCD_GetExtendParameters = nullptr;
    FnCCD_SetExtendParameters pCCD_SetExtendParameters = nullptr;
    FnCCD_InitMeasuring       pCCD_InitMeasuring = nullptr;
    FnCCD_InitMeasuringData   pCCD_InitMeasuringData = nullptr;
    FnCCD_DoneMeasuring       pCCD_DoneMeasuring = nullptr;
    FnCCD_StartMeasuring      pCCD_StartMeasuring = nullptr;
    FnCCD_GetMeasureStatus    pCCD_GetMeasureStatus = nullptr;
    FnCCD_GetData             pCCD_GetData = nullptr;
    FnCCD_GetSerialNumber     pCCD_GetSerialNumber = nullptr;
    FnCCD_GetSensorName       pCCD_GetSensorName = nullptr;
    FnCCD_ClearStrips         pCCD_ClearStrips = nullptr;
    FnCCD_AddStrip            pCCD_AddStrip = nullptr;
    FnCCD_DeleteStrip         pCCD_DeleteStrip = nullptr;
};
