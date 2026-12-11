#include "DeviceController.h"
#include <QCoreApplication>

DeviceController::DeviceController(QObject* parent) : QObject(parent) {
    m_pollTimer.setInterval(10);
    connect(&m_pollTimer, &QTimer::timeout, this, &DeviceController::onPollTimer);
}

DeviceController::~DeviceController() {
    stopAcquisition();
}

bool DeviceController::loadAndInitLibrary(const QString& libBaseName) {
    QString fullPath = QCoreApplication::applicationDirPath() + "/" + libBaseName;
    m_lib.setFileName(fullPath);

    if (!m_lib.load()) {
        m_lib.setFileName(libBaseName);
        if (!m_lib.load()) {
            emit statusChanged("Library load error: " + m_lib.errorString(), true);
            return false;
        }
    }

    pCCD_Init                = reinterpret_cast<FnCCD_Init>(m_lib.resolve("CCD_Init"));
    pCCD_HitTest             = reinterpret_cast<FnCCD_HitTest>(m_lib.resolve("CCD_HitTest"));
    pCCD_CameraReset         = reinterpret_cast<FnCCD_CameraReset>(m_lib.resolve("CCD_CameraReset"));
    pCCD_GetExtendParameters = reinterpret_cast<FnCCD_GetExtendParameters>(m_lib.resolve("CCD_GetExtendParameters"));
    pCCD_SetExtendParameters = reinterpret_cast<FnCCD_SetExtendParameters>(m_lib.resolve("CCD_SetExtendParameters"));
    pCCD_InitMeasuring       = reinterpret_cast<FnCCD_InitMeasuring>(m_lib.resolve("CCD_InitMeasuring"));
    pCCD_InitMeasuringData   = reinterpret_cast<FnCCD_InitMeasuringData>(m_lib.resolve("CCD_InitMeasuringData"));
    pCCD_DoneMeasuring       = reinterpret_cast<FnCCD_DoneMeasuring>(m_lib.resolve("CCD_DoneMeasuring"));
    pCCD_StartMeasuring      = reinterpret_cast<FnCCD_StartMeasuring>(m_lib.resolve("CCD_StartMeasuring"));
    pCCD_GetMeasureStatus    = reinterpret_cast<FnCCD_GetMeasureStatus>(m_lib.resolve("CCD_GetMeasureStatus"));
    pCCD_GetData             = reinterpret_cast<FnCCD_GetData>(m_lib.resolve("CCD_GetData"));
    pCCD_GetSerialNumber     = reinterpret_cast<FnCCD_GetSerialNumber>(m_lib.resolve("CCD_GetSerialNumber"));
    pCCD_GetSensorName       = reinterpret_cast<FnCCD_GetSensorName>(m_lib.resolve("CCD_GetSensorName"));
    pCCD_ClearStrips         = reinterpret_cast<FnCCD_ClearStrips>(m_lib.resolve("CCD_ClearStrips"));
    pCCD_AddStrip            = reinterpret_cast<FnCCD_AddStrip>(m_lib.resolve("CCD_AddStrip"));
    pCCD_DeleteStrip         = reinterpret_cast<FnCCD_DeleteStrip>(m_lib.resolve("CCD_DeleteStrip"));

    if (!pCCD_Init || !pCCD_GetExtendParameters || !pCCD_StartMeasuring) {
        emit statusChanged("Missing required SDK entry points", true);
        return false;
    }

    m_deviceCount = 0;
    if (!pCCD_Init(nullptr, nullptr, &m_deviceCount)) {
        emit statusChanged("CCD_Init returned FALSE", true);
        return false;
    }

    emit statusChanged(QString("Driver initialized (CCD_Init OK, devices found: %1)").arg(m_deviceCount));
    return true;
}

QVector<DeviceInfo> DeviceController::scanConnectedDevices() {
    QVector<DeviceInfo> devices;
    if (!pCCD_Init) return devices;

    if (!m_isRunning) {
        int32_t count = 0;
        if (pCCD_Init(nullptr, nullptr, &count)) {
            m_deviceCount = count;
        }
    }

    for (int32_t id = 0; id < m_deviceCount; ++id) {
        DeviceInfo info;
        info.id         = id;
        info.serial     = pCCD_GetSerialNumber ? QString::fromLatin1(pCCD_GetSerialNumber(id)) : "N/A";
        info.sensorName = pCCD_GetSensorName   ? QString::fromLatin1(pCCD_GetSensorName(id))   : "Unknown";
        devices.append(info);
    }
    return devices;
}

bool DeviceController::selectDevice(int32_t id, TCCDUSBExtendParams& outParams) {
    if (m_isRunning) stopAcquisition();
    if (id < 0 || id >= m_deviceCount) {
        emit statusChanged(QString("Device ID=%1 out of range (found: %2)").arg(id).arg(m_deviceCount), true);
        return false;
    }

    m_currentId = id;
    if (!pCCD_GetExtendParameters(m_currentId, &m_activeParams)) {
        emit statusChanged("Failed to read parameters (CCD_GetExtendParameters)", true);
        return false;
    }

    outParams = m_activeParams;
    emit statusChanged(QString("Active device ID=%1 (Props: 0x%2)")
                       .arg(id)
                       .arg(m_activeParams.dwProperty, 8, 16, QChar('0')).toUpper());
    return true;
}

bool DeviceController::applyParameters(TCCDUSBExtendParams& inOutParams) {
    if (m_currentId < 0 || !pCCD_SetExtendParameters) return false;

    m_activeParams = inOutParams;
    if (!pCCD_SetExtendParameters(m_currentId, &m_activeParams)) {
        emit statusChanged("Failed to write parameters (CCD_SetExtendParameters)", true);
        return false;
    }

    // CCD_SetExtendParameters writes back the actual/clamped hardware values into m_activeParams
    inOutParams = m_activeParams;
    emit statusChanged("Parameters applied (CCD_SetExtendParameters OK)");
    return true;
}


bool DeviceController::applyStrips(const QVector<CcdRect>& strips, TCCDUSBExtendParams& outUpdatedParams) {
    if (m_currentId < 0) return false;

    if (pCCD_ClearStrips && pCCD_AddStrip) {
        if (!pCCD_ClearStrips(m_currentId)) {
            emit statusChanged("CCD_ClearStrips failed", true);
            return false;
        }
        int count = qMin(strips.size(), MAXSTRIPS);
        for (int i = 0; i < count; ++i) {
            if (!pCCD_AddStrip(m_currentId, strips[i])) {
                emit statusChanged(QString("CCD_AddStrip failed at index %1 (strips cannot overlap)").arg(i), true);
                return false;
            }
        }
    } else if (pCCD_SetExtendParameters) {
        m_activeParams.nStripCount = qMin(strips.size(), MAXSTRIPS);
        for (int i = 0; i < m_activeParams.nStripCount; ++i) {
            m_activeParams.rcStrips[i] = strips[i];
        }
        if (!pCCD_SetExtendParameters(m_currentId, &m_activeParams)) {
            emit statusChanged("Failed to set strips via CCD_SetExtendParameters", true);
            return false;
        }
    }

    pCCD_GetExtendParameters(m_currentId, &m_activeParams);
    outUpdatedParams = m_activeParams;
    emit statusChanged(QString("Spectral strips updated: %1 active").arg(m_activeParams.nStripCount));
    return true;
}

bool DeviceController::startAcquisition() {
    if (m_currentId < 0 || m_isRunning) return false;

    int width  = qMax(1, m_activeParams.nNumPixelsH);
    int height = qMax(1, m_activeParams.nNumPixelsV);
    int reads  = qMax(1, m_activeParams.nNumReadOuts);
    m_frameBuffer.resize(width * height * reads);

    bool initOk = (height > 1 && pCCD_InitMeasuringData)
        ? pCCD_InitMeasuringData(m_currentId, m_frameBuffer.data())
        : pCCD_InitMeasuring(m_currentId);

    if (!initOk) {
        emit statusChanged("Measurement init failed (CCD_InitMeasuring)", true);
        return false;
    }

    if (!pCCD_StartMeasuring(m_currentId)) {
        emit statusChanged("Start failed (CCD_StartMeasuring)", true);
        return false;
    }

    m_isRunning = true;
    m_pollTimer.start();
    emit statusChanged("Acquisition running...");
    return true;
}

void DeviceController::stopAcquisition() {
    if (!m_isRunning) return;

    m_pollTimer.stop();
    m_isRunning = false;

    if (pCCD_CameraReset)  pCCD_CameraReset(m_currentId);
    if (pCCD_DoneMeasuring) pCCD_DoneMeasuring(m_currentId);

    emit statusChanged("Acquisition stopped");
}

bool DeviceController::resetCamera() {
    if (m_currentId < 0 || !pCCD_CameraReset) {
        emit statusChanged("CameraReset unavailable (no active device)", true);
        return false;
    }

    if (m_isRunning) {
        m_pollTimer.stop();
        m_isRunning = false;
    }

    bool ok = pCCD_CameraReset(m_currentId);
    if (pCCD_DoneMeasuring) {
        pCCD_DoneMeasuring(m_currentId);
    }

    if (ok) {
        emit statusChanged(QString("Camera reset OK (CCD_CameraReset ID=%1)").arg(m_currentId));
    } else {
        emit statusChanged(QString("CCD_CameraReset failed (ID=%1)").arg(m_currentId), true);
    }
    return ok;
}

void DeviceController::onPollTimer() {
    if (!m_isRunning || m_currentId < 0) return;

    uint32_t status = 0;
    if (!pCCD_GetMeasureStatus(m_currentId, &status)) {
        stopAcquisition();
        emit statusChanged("Status poll failed (CCD_GetMeasureStatus)", true);
        return;
    }

    if (status == STATUS_WAIT_TRIG) {
        emit statusChanged("Waiting for external trigger (STATUS_WAIT_TRIG)...");
        return;
    }

    if (status == STATUS_DATA_READY) {
        if (m_activeParams.nNumPixelsV <= 1 && pCCD_GetData) {
            pCCD_GetData(m_currentId, m_frameBuffer.data());
        }

        emit frameReady(m_frameBuffer, m_activeParams.nNumPixelsH, m_activeParams.nNumPixelsV);

        if (m_isRunning) {
            pCCD_StartMeasuring(m_currentId);
        }
    }
}
