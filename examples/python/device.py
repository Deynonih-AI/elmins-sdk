"""Low-level interface to the Elmins instrument DLL.

This module contains all direct calls to the vendor DLL.  The GUI and other
applications should use the Device class instead of calling ctypes functions
or DLL exports directly.
"""

import ctypes
from pathlib import Path
from typing import Optional

from dll_api import configure_dll_functions


class Device:
    """Wrapper around the instrument DLL for one connected device."""

    def __init__(self, dll_path: Path | str):
        self.dll_path = Path(dll_path)
        self.dll = None
        self.device_id = -1  # Set after CCD_Init / device enumeration.
        self.device_count = 0
        self.available = False
        self.available_device_ids: list[int] = []

    def load(self) -> None:
        """Load the DLL and configure all ctypes function signatures."""
        if not self.dll_path.is_file():
            raise FileNotFoundError(f"DLL file not found: {self.dll_path}")

        self.dll = ctypes.WinDLL(str(self.dll_path))
        configure_dll_functions(self.dll)

    def initialize(self, window_handle: int = 0) -> int:
        """Initialize the DLL; return the number of detected devices."""
        self._require_loaded()
        count = ctypes.c_int(0)
        result = self.dll.CCD_Init(
            ctypes.c_void_p(window_handle) if window_handle else None,
            None,  # The DLL does not use the Prm argument.
            ctypes.byref(count),
        )
        if not result:
            raise RuntimeError("CCD_Init returned FALSE")

        self.device_count = count.value
        self.available_device_ids = []
        self.available = False

        if self.device_count <= 0:
            return self.device_count

        # CCD_Init returns the number of detected devices. The DLL addresses
        # devices by zero-based IDs, so check each reported ID separately.
        # The hardware/API supports up to four devices.
        for device_id in range(min(self.device_count, 4)):
            if bool(self.dll.CCD_HitTest(device_id)):
                self.available_device_ids.append(device_id)

        if self.available_device_ids:
            self.select_device(self.available_device_ids[0])

        return self.device_count

    def select_device(self, device_id: int) -> bool:
        """Select one of the detected devices by its zero-based DLL ID."""
        self._require_loaded()
        device_id = int(device_id)
        if device_id not in self.available_device_ids:
            self.available = False
            raise ValueError(f"Device ID {device_id} is not available.")

        self.device_id = device_id
        self.available = bool(self.dll.CCD_HitTest(self.device_id))
        return self.available

    def _require_loaded(self) -> None:
        if self.dll is None:
            raise RuntimeError("DLL has not been loaded")

    def hit_test(self) -> bool:
        self._require_loaded()
        self.available = bool(self.dll.CCD_HitTest(self.device_id))
        return self.available

    def get_serial_number(self, device_id: int | None = None) -> str:
        """Read a serial number for the active device or a specified detected ID."""
        self._require_loaded()
        target_id = self.device_id if device_id is None else int(device_id)
        if target_id not in self.available_device_ids:
            raise ValueError(f"Device ID {target_id} is not available.")

        value = self.dll.CCD_GetSerialNumber(target_id)
        if not value:
            return "Unavailable"
        return value.decode("mbcs", errors="replace")

    def get_sensor_name(self) -> str:
        self._require_loaded()
        return self.dll.CCD_GetSensorName(self.device_id) or "Unavailable"

    def get_parameter(self, parameter_id: int) -> Optional[float]:
        """Read a floating-point parameter; return None if the DLL reports failure."""
        self._require_loaded()
        value = ctypes.c_float(0.0)
        try:
            if not self.dll.CCD_GetParameter(
                self.device_id, parameter_id, ctypes.byref(value)
            ):
                return None
            return value.value
        except (OSError, ValueError, TypeError):
            return None

    def set_parameter(self, parameter_id: int, value: float) -> bool:
        """Write a floating-point parameter."""
        self._require_loaded()
        try:
            return bool(self.dll.CCD_SetParameter(
                self.device_id, parameter_id, ctypes.c_float(value)
            ))
        except (OSError, ValueError, TypeError):
            return False

    def initialize_measurement_buffer(self, buffer) -> bool:
        """Register a caller-allocated uint32 measurement buffer with the DLL."""
        self._require_loaded()
        pointer = ctypes.cast(buffer, ctypes.POINTER(ctypes.c_uint32))
        return bool(self.dll.CCD_InitMeasuringData(self.device_id, pointer))

    def start_measurement(self) -> bool:
        self._require_loaded()
        return bool(self.dll.CCD_StartMeasuring(self.device_id))

    def get_measurement_status(self) -> Optional[int]:
        """Return the DLL status code, or None if the status call failed."""
        self._require_loaded()
        status = ctypes.c_uint32(0)
        try:
            if not self.dll.CCD_GetMeasureStatus(
                self.device_id, ctypes.byref(status)
            ):
                return None
            return status.value
        except (OSError, ValueError, TypeError):
            return None

    @staticmethod
    def create_measurement_buffer(sample_count: int):
        """Allocate a uint32 buffer large enough for sample_count values."""
        if sample_count <= 0:
            raise ValueError("sample_count must be positive")
        buffer_type = ctypes.c_uint32 * sample_count
        return buffer_type()
