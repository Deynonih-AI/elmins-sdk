#pragma once
#include <cstdint>

// ============================================================================
// Parameter identification numbers (for CCD_SetParameter / CCD_GetParameter)
// ============================================================================
constexpr uint32_t PRM_DIGIT              = 1;  // Digit capacity of CCD-camera
constexpr uint32_t PRM_PIXELRATE          = 2;  // Pixel timing / rate (kHz)
constexpr uint32_t PRM_NUMPIXELS          = 3;  // Number of pixels
constexpr uint32_t PRM_READOUTS           = 4;  // Number of readouts
constexpr uint32_t PRM_EXPTIME            = 5;  // Exposure time
constexpr uint32_t PRM_SYNCHR             = 6;  // Synchronization mode
constexpr uint32_t PRM_NUMPIXELSH         = 7;  // Horizontal pixels (columns of CCD-array)
constexpr uint32_t PRM_NUMPIXELSV         = 8;  // Vertical pixels (rows of CCD-array)
constexpr uint32_t PRM_SUMMING            = 9;  // Summing mode
constexpr uint32_t PRM_DEVICEMODE         = 10; // Device mode (DEVICEMODEA1 / A2 / S)
constexpr uint32_t PRM_STRIPCOUNT         = 11; // Number of strips for spectral mode
constexpr uint32_t PRM_SENSIT             = 14; // Sensitivity mode
constexpr uint32_t PRM_DEVICEPROPERTY     = 15; // Device property bitmask
constexpr uint32_t PRM_PREBURNING         = 16; // Preliminary burning time in seconds
constexpr uint32_t PRM_SHUTERTIME         = 17; // Electronic shutter time (ms)

constexpr uint32_t PRM_STANDLIGHTERDELAY  = 18;
constexpr uint32_t PRM_STANDLIGHTERTIME   = 19;
constexpr uint32_t PRM_SUBMODE            = 20;
constexpr uint32_t PRM_BYTEFROMWORD       = 21;

// Parameters for 08 and [KVADRO_T_DAC, KITAY_4000_DAC]
constexpr uint32_t PRM_K2000              = 0x1000;
constexpr uint32_t PRM_K20001             = 0x1001;
constexpr uint32_t PRM_K20002             = 0x1002;
constexpr uint32_t PRM_K20003             = 0x1003;
constexpr uint32_t PRM_KAdd2000           = 0x1004;
constexpr uint32_t PRM_KAdd20002          = 0x1005;
constexpr uint32_t PRM_KAdd20003          = 0x1006;
constexpr uint32_t PRM_KAdd20004          = 0x1007;
constexpr uint32_t PRM_Offset2000         = 0x1008;
constexpr uint32_t PRM_Offset20001        = 0x1009;
constexpr uint32_t PRM_Offset20002        = 0x1010;
constexpr uint32_t PRM_Offset20003        = 0x1011;
constexpr uint32_t PRM_SortPixels         = 0x1012;

constexpr uint32_t PRM_ShiftAGFT          = 0x1014; // Shift AG FT in mks
constexpr uint32_t PRM_STANDAGPULSE       = 0x1015; // 0 - const, 1 - Impulse
constexpr uint32_t PRM_STANDSTOPTIME      = 0x1016; // Stop time in mks
constexpr uint32_t PRM_STANDLIGTERPULSE   = 0x1017; // Lighter is pulse
constexpr uint32_t PRM_STANDADCFIRSTWORD  = 0x1018;
constexpr uint32_t PRM_STANDADCFIRSTWORD1 = 0x1019;
constexpr uint32_t PRM_STANDADCFIRSTWORD2 = 0x1020;
constexpr uint32_t PRM_STANDADCFIRSTWORD3 = 0x1021;

// ============================================================================
// Synchronization modes
// ============================================================================
constexpr uint32_t SYNCHR_NONE      = 0x01; // Without synchronization
constexpr uint32_t SYNCHR_CONTR     = 0x20; // Positive sync pulse at start of first accumulation
constexpr uint32_t SYNCHR_CONTR_FRS = 0x04; // Clock pulse at start of each accumulation
constexpr uint32_t SYNCHR_CONTR_NEG = 0x08; // Single negative sync pulse for entire registration
constexpr uint32_t SYNCHR_EXT       = 0x10; // Start of first accumulation on rising external edge
constexpr uint32_t SYNCHR_EXT_FRS   = 0x02; // Start of each accumulation on rising external edge

// ============================================================================
// Measurement status codes
// ============================================================================
constexpr uint32_t STATUS_WAIT_DATA  = 1; // Measurement in processing
constexpr uint32_t STATUS_WAIT_TRIG  = 2; // Waiting for synchronization pulse
constexpr uint32_t STATUS_DATA_READY = 3; // Measurement finished

constexpr int MAXSTRIPS = 8;
constexpr int NCAMMAX   = 3;

// ============================================================================
// Device modes
// ============================================================================
constexpr uint32_t DEVICEMODEA1          = 0x0002; // Matrix mode #1
constexpr uint32_t DEVICEMODEA2          = 0x0000; // Matrix mode #2
constexpr uint32_t DEVICEMODES           = 0x0003; // Spectroscopic mode with strips
constexpr uint32_t DEVICEMODESTREAM      = 0x0004;
constexpr uint32_t DEVICEMODEFASTSCAN    = 0x0010;
constexpr uint32_t DEVICEMODESTEND2      = 0x0001;
constexpr uint32_t DEVICEMODESTREAMBYTE  = 0x0020;
constexpr uint32_t DEVICEMODESTREAMBYTE1 = 0x0040;

// ============================================================================
// Device property flags (dwProperty bitmask)
// ============================================================================
constexpr uint32_t DP_SYNCHR_CONTR        = 0x00000001; // SYNCHR_CONTR is enabled
constexpr uint32_t DP_SYNCHR_CONTR_FRS    = 0x00000002; // SYNCHR_CONTR_FRS is enabled
constexpr uint32_t DP_SYNCHR_CONTR_NEG    = 0x00000004; // SYNCHR_CONTR_NEG is enabled
constexpr uint32_t DP_SYNCHR_EXT          = 0x00000008; // SYNCHR_EXT is enabled
constexpr uint32_t DP_SYNCHR_EXT_FRS      = 0x00000010; // SYNCHR_EXT_FRS is enabled
constexpr uint32_t DP_SENSIT              = 0x00000020; // Raised sensitivity mode (first sensor)
constexpr uint32_t DP_MODEA2              = 0x00000040; // Additional matrix mode of the camera
constexpr uint32_t DP_MODES1              = 0x00000080; // Spectroscopic mode #1 of CCD-matrix
constexpr uint32_t DP_MODES2              = 0x00000100; // Spectroscopic mode #2 of CCD-matrix
constexpr uint32_t DP_PREBURNING          = 0x00000200; // Preliminary burning supported
constexpr uint32_t DP_SHUTER              = 0x00000400; // Electronic shutter supported
constexpr uint32_t DP_CLOCKCONTROL        = 0x00000800; // Control ADC clock frequency (nPixelRate)
constexpr uint32_t DP_FASTSCAN            = 0x00001000; // Fast scan mode enabled
constexpr uint32_t DP_STREAMSCAN          = 0x00002000; // Stream scan mode enabled
constexpr uint32_t DP_SENSIT2             = 0x00004000; // Raised sensitivity mode (second sensor)
constexpr uint32_t DP_STENDMODE2          = 0x00008000; // Not used
constexpr uint32_t DP_STENDLIGHTERCONTROL = 0x00010000; // Not used
constexpr uint32_t DP_COLORSENSOR         = 0x00020000; // Color sensor
constexpr uint32_t DP_STREAMSCANBYTE      = 0x00040000; // Byte-per-pixel stream scan mode enabled
constexpr uint32_t DP_STREAMSCANBYTE1     = 0x00080000; // Additional byte-per-pixel stream scan mode
constexpr uint32_t DP_STREAMSCANBYTE3     = 0x00100000;
constexpr uint32_t DP_REGISTERMODE        = 0x00200000; // QUADRO register mode (ALL, LU, RU, LD, RD)
constexpr uint32_t DP_SPIMEMORY           = 0x00400000; // SPI Memory
constexpr uint32_t DP_SHUTTER2            = 0x00800000; // External Shutter #2
constexpr uint32_t DP_SHUTTER3            = 0x01000000; // External Shutter #3

// ============================================================================
// Structures (4-byte aligned to match Delphi records)
// ============================================================================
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

// ============================================================================
// Calling convention & complete DLL function signatures (from ccdusb021_I.pas)
// ============================================================================
#if defined(_WIN32) && !defined(_WIN64)
#define CCD_CALL __stdcall
#else
#define CCD_CALL
#endif

using TCallBackDataReady = void (CCD_CALL*)();

// Initialization & device discovery
using FnCCD_Init                = bool (CCD_CALL*)(void* ahAppWnd, const char* Prm, int32_t* ID);
using FnCCD_HitTest             = bool (CCD_CALL*)(int32_t ID);
using FnCCD_CameraReset         = bool (CCD_CALL*)(int32_t ID);
using FnCCD_GetSerialNum        = bool (CCD_CALL*)(int32_t ID, char** sernum);
using FnCCD_GetSerialNumber     = const char* (CCD_CALL*)(int32_t ID);
using FnCCD_GetSensorName       = const char* (CCD_CALL*)(int32_t ID);
using FnCCD_GetID               = bool (CCD_CALL*)(const char* sernum, int32_t* ID);

// Parameters read / write
using FnCCD_SetParameters       = bool (CCD_CALL*)(int32_t ID, TCCDUSBParams* Prms);
using FnCCD_SetExtendParameters = bool (CCD_CALL*)(int32_t ID, TCCDUSBExtendParams* Prms);
using FnCCD_GetParameters       = bool (CCD_CALL*)(int32_t ID, TCCDUSBParams* Prms);
using FnCCD_GetExtendParameters = bool (CCD_CALL*)(int32_t ID, TCCDUSBExtendParams* Prms);
using FnCCD_SetParameter        = bool (CCD_CALL*)(int32_t ID, uint32_t dwPrmID, float Prm);
using FnCCD_GetParameter        = bool (CCD_CALL*)(int32_t ID, uint32_t dwPrmID, float* Prm);

// Measurement control
using FnCCD_InitMeasuring         = bool (CCD_CALL*)(int32_t ID);
using FnCCD_InitMeasuringCallBack = bool (CCD_CALL*)(int32_t ID, TCallBackDataReady callbackfun);
using FnCCD_InitMeasuringData     = bool (CCD_CALL*)(int32_t ID, uint32_t* apData);
using FnCCD_DoneMeasuring         = bool (CCD_CALL*)(int32_t ID);
using FnCCD_StartWaitMeasuring    = bool (CCD_CALL*)(int32_t ID);
using FnCCD_StartMeasuring        = bool (CCD_CALL*)(int32_t aID);
using FnCCD_GetMeasureStatus      = bool (CCD_CALL*)(int32_t ID, uint32_t* adwStatus);
// Data acquisition
using FnCCD_GetData     = bool (CCD_CALL*)(int32_t ID, uint32_t* pData);
using FnCCD_GetDataWord = bool (CCD_CALL*)(int32_t ID, uint16_t* pData);
using FnCCD_GetDataByte = bool (CCD_CALL*)(int32_t ID, uint8_t* pData);
// Spectral strips management (DEVICEMODES)
using FnCCD_ClearStrips  = bool (CCD_CALL*)(int32_t ID);
using FnCCD_AddStrip     = bool (CCD_CALL*)(int32_t ID, CcdRect arcStrip);
using FnCCD_DeleteStrip  = bool (CCD_CALL*)(int32_t ID, int32_t Index);
// External sync pins & service functions
using FnCCDUSB_SetPIN0            = bool (CCD_CALL*)(int32_t ID, bool OnOff);
using FnCCDUSB_SetPIN3            = bool (CCD_CALL*)(bool OnOff);
using FnCCDUSB_SetPIN4            = bool (CCD_CALL*)(bool OnOff);
using FnCCDUSB_SynchPIN           = bool (CCD_CALL*)();
using FnSetWordUSBExt             = bool (CCD_CALL*)(int32_t ID, uint8_t bRequest, uint16_t wValue, uint16_t wIndex);
using FnCCDDCOM_DisconectDCOM     = bool (CCD_CALL*)(int32_t ID);
using FnCCDDCOM_SetDCOMRemoteName = bool (CCD_CALL*)(int32_t ID, const char* RemoteName);
