QT += core gui widgets svg
CONFIG += c++17

win32 {
    LIBS += -ldwmapi
    contains(QT_ARCH, x86_64) {
        PLATFORM_DIR = win64
    } else {
        PLATFORM_DIR = win32
    }
}
unix:!macx {
    PLATFORM_DIR = linux64
    LIBS += -ldl
    QMAKE_LFLAGS += -Wl,-rpath,\'\$$ORIGIN\'
}

DESTDIR     = $$PWD/bin/$$PLATFORM_DIR
OBJECTS_DIR = $$PWD/build/$$PLATFORM_DIR/obj
MOC_DIR     = $$PWD/build/$$PLATFORM_DIR/moc
RCC_DIR     = $$PWD/build/$$PLATFORM_DIR/rcc
UI_DIR      = $$PWD/build/$$PLATFORM_DIR/ui

INCLUDEPATH += $$PWD/include \
               $$PWD/src

HEADERS += \
    include/ccd_api.h \
    src/core/DeviceController.h \
    src/ui/MainWindow.h

SOURCES += \
    src/main.cpp \
    src/core/DeviceController.cpp \
    src/ui/MainWindow.cpp

RESOURCES += \
    resources/resources.qrc

LIB_SRC = $$shell_path($$PWD/libs/$$PLATFORM_DIR/*)
LIB_DST = $$shell_path($$DESTDIR)

# Штатное кроссплатформенное копирование библиотек из libs/<platform> в bin/<platform>
driver_libs.files = $$files($$PWD/libs/$$PLATFORM_DIR/*)
driver_libs.path  = $$DESTDIR
COPIES += driver_libs
