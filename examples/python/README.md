# Elmins SDK — Python Integration Example

[English](#english) | [Русский](#русский)

---

# English

A Python/PySide6 example demonstrating how to integrate an Elmins instrument with a Windows application through the vendor-provided DLL.

The example provides a graphical interface for configuring scan parameters, acquiring signal data, viewing the live signal plot and histogram, and selecting an instrument by its serial number.

## Application screenshot

![Elmins SDK — Python integration example](examples/python/docs/images/python-sdk-example.png)

## Features

- Initialize and detect instruments using `CCD_Init`.
- Detect up to four instruments, checking their availability with `CCD_HitTest`.
- Select the active instrument from the **Serial Number** drop-down list.
- Read and change instrument parameters.
- Configure exposure time, readouts, synchronization and other supported settings.
- Start scan sequences and receive measurement data.
- Display the acquired signal as a plot and a histogram.
- Show application and measurement events in the event log.
- Zoom the signal plot for closer inspection.

## Project structure

```text
elmins_python_sdk/
├── main.py                 # Application entry point
├── device.py               # Instrument control through the DLL
├── dll_api.py              # DLL constants and ctypes declarations
├── requirements.txt        # Python dependencies
├── dll/
│   └── CCDUSBDCOM01.DLL    # Vendor DLL (provided separately)
├── gui/
│   ├── __init__.py
│   ├── main_window.py      # Main application window
│   └── widgets.py          # Signal plot and histogram widgets
└── docs/
    └── images/
        └── python-sdk-example.png
```

## Module responsibilities

| File | Description |
|---|---|
| `main.py` | Starts the GUI application. |
| `device.py` | Loads the DLL and contains the direct calls to its exported functions. This module provides the instrument-control layer independently of the GUI. |
| `dll_api.py` | Defines parameter identifiers, flags, operating modes and `ctypes` function signatures. |
| `gui/main_window.py` | Implements the application window and connects the user interface to the `Device` class. |
| `gui/widgets.py` | Contains the signal plot and histogram widgets. |

The GUI does not call DLL functions directly. Instrument operations are performed through `device.py`.

## Requirements

- Windows
- 64-bit Python (for the 64-bit DLL)
- The matching Elmins instrument DLL: `CCDUSBDCOM01.DLL`
- PySide6

Install the Python dependency:

```bash
python -m pip install -r requirements.txt
```

## Setup and launch

1. Clone or download this repository.
2. Copy the matching vendor DLL into the `dll` directory:

   ```text
   dll/CCDUSBDCOM01.DLL
   ```

3. Create and activate a virtual environment (recommended):

   ```powershell
   py -3 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Start the example:

   ```powershell
   python main.py
   ```

Use a Python interpreter whose architecture (32-bit or 64-bit) matches the DLL. The supplied project setup is intended for the 64-bit DLL.

## Selecting an instrument

During initialization, `CCD_Init` returns the number of detected instruments (up to four). The application checks the corresponding device IDs with `CCD_HitTest`.

Available instruments are shown in the **Serial Number** drop-down list in the top panel. The selected list item stores the corresponding `device_id`. When the selection changes, the application switches the active device and refreshes the displayed device information and parameters.

The selector is disabled while a measurement sequence is running.

## Using the instrument-control module separately

The `device.py` module is designed to separate instrument control from the GUI. It can be imported by another Python application together with `dll_api.py`.

A simplified usage outline:

```python
from pathlib import Path

from device import Device
from dll_api import PRM_READOUTS

device = Device(Path("dll/CCDUSBDCOM01.DLL"))
device.load()

detected_count = device.initialize(window_handle=0)

if detected_count == 0 or not device.available:
    raise RuntimeError("No available instrument detected")

print("Active device ID:", device.device_id)
print("Serial number:", device.get_serial_number())

if not device.set_parameter(PRM_READOUTS, 2):
    raise RuntimeError("Failed to set readouts")
```

Refer to `device.py` and `dll_api.py` for the available methods and function declarations.

## Measurement mode

This example uses the ordinary measurement registration workflow. It does not use the isochronous USB streaming mode and therefore does not call `CCD_DoneMeasuring`.

## Notes

- The vendor DLL is not included in this repository. Obtain the correct DLL from the instrument/software package.
- The DLL API and the instrument firmware determine which parameters and operating modes are available.
- Only one controlling application should operate a given instrument at a time.
- The example is an integration reference, not a replacement for the vendor DLL.

---

# Русский

Пример интеграции прибора Elmins с приложением на Python через DLL производителя. Графический интерфейс построен на PySide6.

Программа позволяет настраивать параметры сканирования, запускать измерения, просматривать сигнал и его гистограмму, а также выбирать прибор по серийному номеру.

## Скриншот программы

![Elmins SDK — пример интеграции на Python](examples/python/docs/images/python-sdk-example.png)

## Возможности

- Инициализация и обнаружение приборов с помощью `CCD_Init`.
- Обнаружение до четырёх приборов и проверка их доступности через `CCD_HitTest`.
- Выбор активного прибора в выпадающем списке **Serial Number**.
- Чтение и изменение параметров прибора.
- Настройка времени экспозиции, количества считываний, синхронизации и других поддерживаемых параметров.
- Запуск последовательности измерений и получение данных.
- Отображение сигнала в виде графика и гистограммы.
- Журнал событий и результатов измерений.
- Масштабирование графика сигнала.

## Структура проекта

```text
elmins_python_sdk/
├── main.py                 # Точка входа приложения
├── device.py               # Управление прибором через DLL
├── dll_api.py              # Константы и объявления ctypes
├── requirements.txt        # Зависимости Python
├── dll/
│   └── CCDUSBDCOM01.DLL    # DLL производителя (поставляется отдельно)
├── gui/
│   ├── __init__.py
│   ├── main_window.py      # Главное окно приложения
│   └── widgets.py          # График сигнала и гистограмма
└── docs/
    └── images/
        └── python-sdk-example.png
```

## Назначение модулей

| Файл | Назначение |
|---|---|
| `main.py` | Запуск графического приложения. |
| `device.py` | Загрузка DLL и непосредственные вызовы экспортируемых ею функций. Модуль управления прибором не зависит от GUI. |
| `dll_api.py` | Идентификаторы параметров, флаги, режимы и сигнатуры функций `ctypes`. |
| `gui/main_window.py` | Главное окно и связь интерфейса с классом `Device`. |
| `gui/widgets.py` | Виджеты графика сигнала и гистограммы. |

Графический интерфейс не вызывает функции DLL напрямую. Все операции с прибором выполняются через `device.py`.

## Требования

- Windows
- 64-разрядный Python (для 64-разрядной DLL)
- Соответствующая DLL прибора Elmins: `CCDUSBDCOM01.DLL`
- PySide6

Установка зависимостей:

```bash
python -m pip install -r requirements.txt
```

## Установка и запуск

1. Клонируйте репозиторий или скачайте его архив.
2. Поместите DLL производителя в каталог `dll`:

   ```text
   dll/CCDUSBDCOM01.DLL
   ```

3. Создайте и активируйте виртуальное окружение (рекомендуется):

   ```powershell
   py -3 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Установите зависимости:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Запустите пример:

   ```powershell
   python main.py
   ```

Разрядность Python должна совпадать с разрядностью DLL. Текущая конфигурация проекта рассчитана на 64-разрядную DLL.

## Выбор прибора

При инициализации `CCD_Init` возвращает количество обнаруженных приборов (до четырёх). Затем программа проверяет соответствующие идентификаторы устройств с помощью `CCD_HitTest`.

Доступные приборы отображаются в выпадающем списке **Serial Number** в верхней панели окна. Для каждого пункта списка внутри программы хранится соответствующий `device_id`. При выборе другого серийного номера программа переключается на соответствующий прибор и обновляет его информацию и параметры.

Во время выполнения последовательности измерений список выбора заблокирован.

## Использование модуля управления отдельно от GUI

Модуль `device.py` отделяет управление прибором от графического интерфейса. Его можно использовать в другом Python-приложении вместе с `dll_api.py`.

Упрощённый пример:

```python
from pathlib import Path

from device import Device
from dll_api import PRM_READOUTS

device = Device(Path("dll/CCDUSBDCOM01.DLL"))
device.load()

detected_count = device.initialize(window_handle=0)

if detected_count == 0 or not device.available:
    raise RuntimeError("Прибор не обнаружен или недоступен")

print("ID активного прибора:", device.device_id)
print("Серийный номер:", device.get_serial_number())

if not device.set_parameter(PRM_READOUTS, 2):
    raise RuntimeError("Не удалось установить количество считываний")
```

Полный перечень методов и объявлений функций приведён в `device.py` и `dll_api.py`.

## Режим измерений

В примере используется обычный режим регистрации измерений. Изохронный режим потоковой передачи по USB не используется, поэтому функция `CCD_DoneMeasuring` не вызывается.

## Примечания

- DLL производителя не включена в репозиторий. Используйте DLL из комплекта программного обеспечения прибора.
- Доступность параметров и режимов определяется API DLL и прошивкой прибора.
- Одновременно управлять одним прибором должна только одна программа.
- Проект служит примером интеграции с DLL и не заменяет библиотеку производителя.
