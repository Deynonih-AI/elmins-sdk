# Elmins SR SDK — Qt 5 Example (`elmins_sr_sdk_qt_example`)

**[English](#english) | [Русский](#русский)**

![Elmins SR SDK Telemetry Command Center](docs/screenshot.png)

---

<a name="english"></a>
## English

Cross-platform **C++ / Qt 5.14.2** reference application demonstrating integration with **Elmins CCD/CMOS spectrometers and linear/matrix detectors** via the `CCDUSBDCOM01` dynamic library (`CCDUSBDCOM01.dll` on Windows / `libCCDUSBDCOM01.so` on Linux).

Designed with a **Dark Telemetry** interface, the project intentionally keeps the **hardware control logic (`DeviceController`)** clean, linear, and separated from the visualization layer so SDK users can easily study and reuse the API calls.

### Key Features

- **Multi-Device Discovery & Selection:** Scans all available USB slots (`ID = 0..2`) via `CCD_HitTest`, retrieves sensor names (`CCD_GetSensorName`) and serial numbers (`CCD_GetSerialNumber`), and switches active devices on the fly.
- **Hardware Capability Filtering (`dwProperty`):** Reads the device capability bitmask (`DP_*` flags) upon connection, dynamically filters unsupported synchronization and device modes from dropdowns, and disables controls for unsupported features (pre-burning, electronic shutter, high sensitivity, spectral strips).
- **Full Extended Parameter Control:** Reads and updates `TCCDUSBExtendParams` via `CCD_GetExtendParameters` / `CCD_SetExtendParameters`.
- **Spectral Strips Management (`DEVICEMODES`):** Dedicated tab for configuring up to 8 non-overlapping spectral regions (`nStripCount` and `rcStrips`) using `CCD_ClearStrips` and `CCD_AddStrip`.
- **Real-Time Telemetry & Statistics:**
  - Interactive 1D signal profile oscilloscope with hover crosshair (`PX` / `ADC` readout).
  - 32-bin intensity distribution histogram with peak highlighting.
  - Live frame statistics (`MIN`, `MAX`, `MEAN`, `RMS`).

### Project Structure

```text
elmins_sr_sdk_qt_example/
├── CMakeLists.txt                  # CMake build script (Windows / Linux)
├── elmins_sr_sdk_qt_example.pro    # qmake project file (Qt 5.14.2+)
├── include/
│   └── ccd_api.h                   # C/C++ ported constants, packed structs, and function pointers
├── src/
│   ├── main.cpp                    # Application entry point & Dark Telemetry QSS loader
│   ├── core/                       # <--- START HERE TO STUDY THE SDK API
│   │   ├── DeviceController.h      # Driver lifecycle, polling loop, and buffer management
│   │   └── DeviceController.cpp
│   └── ui/                         # Visualization widgets (QPainter scope, histogram, stats)
│       ├── MainWindow.h
│       └── MainWindow.cpp
├── resources/
│   ├── resources.qrc
│   ├── icons/app_icon.svg
│   └── styles/dark_telemetry.qss
└── libs/                           # Place platform driver binaries here before building
    ├── win32/
    ├── win64/
    └── linux64/
```

### SDK API Call Flow (`DeviceController`)

The core workflow implemented in `src/core/DeviceController.cpp` follows the standard driver sequence:

1. **Initialization:** `CCD_Init()` — initializes the USB driver subsystem before any other calls.
2. **Device Enumeration:** `CCD_HitTest(id)` — probes device indices `0..NCAMMAX-1` and fetches `CCD_GetSensorName(id)` / `CCD_GetSerialNumber(id)`.
3. **Configuration:**
   - `CCD_GetExtendParameters(id, &params)` — reads current hardware settings and `dwProperty` flags.
   - `CCD_SetExtendParameters(id, &params)` — applies updated exposure, readouts, sync mode, and clock rate.
   - `CCD_ClearStrips(id)` / `CCD_AddStrip(id, rect)` — configures spectral strips when `DEVICEMODES` is supported.
4. **Acquisition Loop:**
   - `CCD_InitMeasuring(id)` (or `CCD_InitMeasuringData` for 2D matrix mode) — prepares acquisition buffers.
   - `CCD_StartMeasuring(id)` — triggers frame capture.
   - `CCD_GetMeasureStatus(id, &status)` — polls until `STATUS_DATA_READY`.
   - `CCD_GetData(id, buffer)` — transfers pixel intensities (`DWORD` array) to host memory.
   - `CCD_CameraReset(id)` & `CCD_DoneMeasuring(id)` — cleanly aborts and releases resources on stop.

### Build & Run Instructions

#### Prerequisites
- **Qt 5.14.2** (or newer Qt 5.x) with `Widgets` and `Svg` modules.
- **Windows:** MinGW 7.3.0 (64-bit / 32-bit) or MSVC 2017+.
- **Linux:** GCC/Clang with `build-essential` and Qt5 development packages (`qt5-default` / `qtbase5-dev`, `libqt5svg5-dev`).

#### 1. Place Driver Libraries
Copy the vendor libraries matching your target architecture into the corresponding `libs/` subfolder (they will be automatically copied next to the executable during build):
- **Windows 64-bit:** `libs/win64/CCDUSBDCOM01.dll` (+ `CyUSB2Ormins.dll` if required)
- **Windows 32-bit:** `libs/win32/CCDUSBDCOM01.dll`
- **Linux 64-bit:** `libs/linux64/libCCDUSBDCOM01.so`

#### 2. Build with qmake (Qt Creator or CLI)
```bash
mkdir build_release && cd build_release
qmake ../elmins_sr_sdk_qt_example.pro
make -j$(nproc)   # or mingw32-make on Windows
```
The compiled binary and driver libraries will be placed in `bin/<platform>/`.

#### 3. Build with CMake
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
```

#### Linux Deployment Notes
- Ensure `libCCDUSBDCOM01.so` exports symbols with exact case matching (`CCD_Init`, `CCD_HitTest`, etc.), as `dlopen`/`QLibrary::resolve` on Linux is case-sensitive.
- Both `qmake` and `CMakeLists.txt` configure `$ORIGIN` RPATH so the executable automatically loads `libCCDUSBDCOM01.so` from its own directory without requiring `LD_LIBRARY_PATH`.

---

<a name="русский"></a>
## Русский

Кроссплатформенный пример приложения на **C++ / Qt 5.14.2**, демонстрирующий работу с **ПЗС/КМОП-спектрометрами и линейными/матричными регистраторами Elmins** через динамическую библиотеку `CCDUSBDCOM01` (`CCDUSBDCOM01.dll` в Windows / `libCCDUSBDCOM01.so` в Linux).

Интерфейс выполнен в стиле **Dark Telemetry**, при этом **логика управления прибором (`DeviceController`)** намеренно выделена в чистый, линейный модуль и отделена от слоя визуализации, чтобы разработчики могли легко изучать и переиспользовать вызовы API.

### Основные возможности

- **Поиск и выбор устройств:** сканирование доступных USB-слотов (`ID = 0..2`) через `CCD_HitTest`, получение имени сенсора (`CCD_GetSensorName`) и серийного номера (`CCD_GetSerialNumber`), переключение активного прибора на лету.
- **Фильтрация возможностей по `dwProperty`:** при подключении считывается битовая маска свойств прибора (флаги `DP_*`), из выпадающих списков автоматически удаляются неподдерживаемые режимы работы и синхронизации, а недоступные элементы управления (предварительный обжиг, электронный затвор, повышенная чувствительность, спектральные полосы) блокируются.
- **Управление расширенными параметрами:** чтение и запись структуры `TCCDUSBExtendParams` через `CCD_GetExtendParameters` / `CCD_SetExtendParameters`.
- **Настройка спектральных полос (`DEVICEMODES`):** отдельная вкладка с таблицей для задания до 8 непересекающихся областей (`nStripCount` и `rcStrips`) с помощью `CCD_ClearStrips` и `CCD_AddStrip`.
- **Телеметрия и статистика в реальном времени:**
  - Интерактивный график профиля сигнала с перекрестием курсора (отображение индекса пикселя `PX` и уровня `ADC`).
  - Гистограмма распределения интенсивности (32 интервала) с подсветкой пикового значения.
  - Карточки статистики по кадру (`MIN`, `MAX`, `MEAN`, `RMS`).

### Структура проекта

```text
elmins_sr_sdk_qt_example/
├── CMakeLists.txt                  # Сценарий сборки CMake (Windows / Linux)
├── elmins_sr_sdk_qt_example.pro    # Файл проекта qmake (Qt 5.14.2+)
├── include/
│   └── ccd_api.h                   # Портированные константы, структуры и сигнатуры функций
├── src/
│   ├── main.cpp                    # Точка входа и загрузка темы Dark Telemetry
│   ├── core/                       # <--- ОСНОВНОЙ КОД РАБОТЫ С SDK API
│   │   ├── DeviceController.h      # Жизненный цикл драйвера, цикл опроса и буферы данных
│   │   └── DeviceController.cpp
│   └── ui/                         # Слой визуализации (график, гистограмма, статистика)
│       ├── MainWindow.h
│       └── MainWindow.cpp
├── resources/
│   ├── resources.qrc
│   ├── icons/app_icon.svg
│   └── styles/dark_telemetry.qss
└── libs/                           # Каталог для библиотек драйвера под целевую ОС
    ├── win32/
    ├── win64/
    └── linux64/
```

### Последовательность вызовов SDK API (`DeviceController`)

Базовый цикл работы с прибором в `src/core/DeviceController.cpp`:

1. **Инициализация:** `CCD_Init()` — обязательная инициализация USB-драйвера до вызова любых других функций.
2. **Поиск приборов:** `CCD_HitTest(id)` — опрос индексов `0..NCAMMAX-1` и получение информации через `CCD_GetSensorName(id)` / `CCD_GetSerialNumber(id)`.
3. **Настройка параметров:**
   - `CCD_GetExtendParameters(id, &params)` — чтение текущих параметров и маски `dwProperty`.
   - `CCD_SetExtendParameters(id, &params)` — применение времени экспозиции, числа накоплений, режима синхронизации и частоты АЦП.
   - `CCD_ClearStrips(id)` / `CCD_AddStrip(id, rect)` — задание спектральных полос при поддержке режима `DEVICEMODES`.
4. **Цикл регистрации:**
   - `CCD_InitMeasuring(id)` (или `CCD_InitMeasuringData` для матричного режима) — подготовка буфера измерения.
   - `CCD_StartMeasuring(id)` — запуск экспозиции кадра.
   - `CCD_GetMeasureStatus(id, &status)` — опрос готовности до получения `STATUS_DATA_READY`.
   - `CCD_GetData(id, buffer)` — вычитка массива интенсивностей (`DWORD`) в память ПК.
   - `CCD_CameraReset(id)` и `CCD_DoneMeasuring(id)` — корректное прерывание и освобождение ресурсов при остановке.

### Сборка и запуск

#### Требования
- **Qt 5.14.2** (или новее в ветке Qt 5.x) с модулями `Widgets` и `Svg`.
