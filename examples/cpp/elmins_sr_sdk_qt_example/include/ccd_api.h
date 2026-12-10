#pragma once
#include <cstdint>

constexpr uint32_t PRM_DIGIT          = 1;
constexpr uint32_t PRM_PIXELRATE      = 2;
constexpr uint32_t PRM_NUMPIXELS      = 3;
constexpr uint32_t PRM_READOUTS       = 4;
constexpr uint32_t PRM_EXPTIME        = 5;
constexpr uint32_t PRM_SYNCHR         = 6;
constexpr uint32_t PRM_NUMPIXELSH     = 7;
constexpr uint32_t PRM_NUMPIXELSV     = 8;
constexpr uint32_t PRM_SUMMING        = 9;
constexpr uint32_t PRM_DEVICEMODE     = 10;
constexpr uint32_t PRM_STRIPCOUNT     = 11;
constexpr uint32_t PRM_SENSIT         = 14;
constexpr uint32_t PRM_DEVICEPROPERTY = 15;
constexpr uint32_t PRM_PREBURNING     = 16;
constexpr uint32_t PRM_SHUTERTIME     = 17;

// Synchronization modes
constexpr uint32_t SYNCHR_NONE      = 0x01;
constexpr uint32_t SYNCHR_CONTR     = 0x20;
constexpr uint32_t SYNCHR_CONTR_FRS = 0x04;
constexpr uint32_t SYNCHR_CONTR_NEG = 0x08;
constexpr uint32_t SYNCHR_EXT       = 0x10;
constexpr uint32_t SYNCHR_EXT_FRS   = 0x02;

// Measurement status
constexpr uint32_t STATUS_WAIT_DATA  = 1;
constexpr uint32_t STATUS_WAIT_TRIG  = 2;
constexpr uint32_t STATUS_DATA_READY = 3;

// Device modes
constexpr uint32_t DEVICEMODEA1         = 0x0002;
constexpr uint32_t DEVICEMODEA2         = 0x0000;
constexpr uint32_t DEVICEMODES          = 0x0003;
constexpr uint32_t DEVICEMODESTREAM     = 0x0004;
constexpr uint32_t DEVICEMODEFASTSCAN   = 0x0010;
constexpr uint32_t DEVICEMODESTEND2     = 0x0001;
constexpr uint32_t DEVICEMODESTREAMBYTE = 0x0020;

// Device properties (dwProperty bitmask)
constexpr uint32_t DP_SYNCHR_CONTR        = 0x00000001;
constexpr uint32_t DP_SYNCHR_CONTR_FRS    = 0x00000002;
constexpr uint32_t DP_SYNCHR_CONTR_NEG    = 0x00000004;
constexpr uint32_t DP_SYNCHR_EXT          = 0x00000008;
constexpr uint32_t DP_SYNCHR_EXT_FRS      = 0x00000010;
constexpr uint32_t DP_SENSIT              = 0x00000020;
constexpr uint32_t DP_MODEA2              = 0x00000040;
constexpr uint32_t DP_MODES1              = 0x00000080;
constexpr uint32_t DP_MODES2              = 0x00000100;
constexpr uint32_t DP_PREBURNING          = 0x00000200;
constexpr uint32_t DP_SHUTER              = 0x00000400;
constexpr uint32_t DP_CLOCKCONTROL        = 0x00000800;
constexpr uint32_t DP_FASTSCAN            = 0x00001000;
constexpr uint32_t DP_STREAMSCAN          = 0x00002000;
constexpr uint32_t DP_SENSIT2             = 0x00004000;
constexpr uint32_t DP_STENDMODE2          = 0x00008000;
constexpr uint32_t DP_STENDLIGHTERCONTROL = 0x00010000;
constexpr uint32_t DP_COLORSENSOR         = 0x00020000;
constexpr uint32_t DP_STREAMSCANBYTE      = 0x00040000;
constexpr uint32_t DP_STREAMSCANBYTE1     = 0x00080000;
constexpr uint32_t DP_STREAMSCANBYTE3     = 0x00100000;
constexpr uint32_t DP_REGISTERMODE        = 0x00200000;
constexpr uint32_t DP_SPIMEMORY           = 0x00400000;
constexpr uint32_t DP_SHUTTER2            = 0x00800000;
constexpr uint32_t DP_SHUTTER3            = 0x01000000;

constexpr int MAXSTRIPS = 8;
constexpr int NCAMMAX   = 3;

struct CcdRect {
    int32_t left;
    int32_t top;
    int32_t right;
    int32_t bottom;
};

#pragma pack(push, 4)
struct TCCDUSBParams {
    uint32_t dwDigitCapacity;
    int32_t  nPixelRate;
    int32_t  nNumPixels;
    int32_t  nNumReadOuts;
    int32_t  nExposureTime;
    uint32_t dwSynchr;
};

struct TCCDUSBExtendParams {
    uint32_t dwDigitCapacity;
    int32_t  nPixelRate;
    int32_t  nNumPixelsH;
    int32_t  nNumPixelsV;
    uint32_t Reserve1;
    uint32_t Reserve2;

    int32_t  nNumReadOuts;
    float    sPreBurning;
    float    sExposureTime;
    float    sTime2;
    uint32_t dwSynchr;
    uint8_t  bSummingMode;

    uint32_t dwDeviceMode;
    int32_t  nStripCount;
    CcdRect  rcStrips[MAXSTRIPS];
    int32_t  Reserve11;

    uint32_t dwSensitivity;
    uint32_t dwProperty;
    float    sShuterTime;
    uint32_t Reserve6;
    uint32_t Reserve7;
    uint32_t Reserve8;
    uint32_t Reserve9;
    uint32_t Reserve10;
};
#pragma pack(pop)

#if defined(_WIN32) && !defined(_WIN64)
  #define CCD_CALL __stdcall
#else
  #define CCD_CALL
#endif

using FnCCD_Init                = bool (CCD_CALL*)(void* ahAppWnd, const char* Prm, int32_t* ID);
using FnCCD_HitTest             = bool (CCD_CALL*)(int32_t ID);
using FnCCD_CameraReset         = bool (CCD_CALL*)(int32_t ID);
using FnCCD_GetExtendParameters = bool (CCD_CALL*)(int32_t ID, TCCDUSBExtendParams* Prms);
using FnCCD_SetExtendParameters = bool (CCD_CALL*)(int32_t ID, TCCDUSBExtendParams* Prms);
using FnCCD_SetParameter        = bool (CCD_CALL*)(int32_t ID, uint32_t dwPrmID, float Prm);
using FnCCD_InitMeasuring       = bool (CCD_CALL*)(int32_t ID);
using FnCCD_InitMeasuringData   = bool (CCD_CALL*)(int32_t ID, uint32_t* apData);
using FnCCD_DoneMeasuring       = bool (CCD_CALL*)(int32_t ID);
using FnCCD_StartMeasuring      = bool (CCD_CALL*)(int32_t ID);
using FnCCD_GetMeasureStatus    = bool (CCD_CALL*)(int32_t ID, uint32_t* adwStatus);
using FnCCD_GetData             = bool (CCD_CALL*)(int32_t ID, uint32_t* pData);
using FnCCD_GetSerialNumber     = const char* (CCD_CALL*)(int32_t ID);
using FnCCD_GetSensorName       = const char* (CCD_CALL*)(int32_t ID);
using FnCCD_ClearStrips         = bool (CCD_CALL*)(int32_t ID);
using FnCCD_AddStrip            = bool (CCD_CALL*)(int32_t ID, CcdRect arcStrip);
using FnCCD_DeleteStrip         = bool (CCD_CALL*)(int32_t ID, int32_t Index);
