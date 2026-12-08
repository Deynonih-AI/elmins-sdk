"""Public DLL definitions for the Elmins instrument SDK example.

Copy this file into your application and import the constants/functions you need.
The DLL itself remains the device vendor's binary library.
"""
import ctypes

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


def configure_dll_functions(dll):
    """Declare ctypes signatures for the DLL functions used by this example."""
    dll.CCD_Init.argtypes = [
        ctypes.c_void_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_int)
    ]
    dll.CCD_Init.restype = ctypes.c_bool

    dll.CCD_HitTest.argtypes = [ctypes.c_int]
    dll.CCD_HitTest.restype = ctypes.c_bool

    dll.CCD_GetSerialNumber.argtypes = [ctypes.c_int]
    dll.CCD_GetSerialNumber.restype = ctypes.c_char_p

    dll.CCD_GetSensorName.argtypes = [ctypes.c_int]
    dll.CCD_GetSensorName.restype = ctypes.c_wchar_p

    dll.CCD_GetParameter.argtypes = [
        ctypes.c_int, ctypes.c_uint32, ctypes.POINTER(ctypes.c_float)
    ]
    dll.CCD_GetParameter.restype = ctypes.c_bool

    dll.CCD_SetParameter.argtypes = [
        ctypes.c_int, ctypes.c_uint32, ctypes.c_float
    ]
    dll.CCD_SetParameter.restype = ctypes.c_bool

    dll.CCD_InitMeasuringData.argtypes = [
        ctypes.c_int, ctypes.POINTER(ctypes.c_uint32)
    ]
    dll.CCD_InitMeasuringData.restype = ctypes.c_bool

    dll.CCD_StartMeasuring.argtypes = [ctypes.c_int]
    dll.CCD_StartMeasuring.restype = ctypes.c_bool

    dll.CCD_GetMeasureStatus.argtypes = [
        ctypes.c_int, ctypes.POINTER(ctypes.c_uint32)
    ]
    dll.CCD_GetMeasureStatus.restype = ctypes.c_bool
