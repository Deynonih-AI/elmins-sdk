cmake_minimum_required(VERSION 3.14)
project(elmins_sr_sdk_qt_example LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)

find_package(Qt5 5.14 COMPONENTS Widgets Svg REQUIRED)

if(WIN32)
    if(CMAKE_SIZEOF_VOID_P EQUAL 8)
        set(PLATFORM_DIR "win64")
    else()
        set(PLATFORM_DIR "win32")
    endif()
elseif(WIN32)
    target_link_libraries(${PROJECT_NAME} PRIVATE dwmapi)
endif()
if(UNIX)
    set(PLATFORM_DIR "linux64")
endif()

set(OUT_DIR "${CMAKE_SOURCE_DIR}/bin/${PLATFORM_DIR}")
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY "${OUT_DIR}")

if(WIN32)
    target_link_libraries(${PROJECT_NAME} PRIVATE dwmapi)
endif()
if(UNIX)
    set(CMAKE_BUILD_RPATH "$ORIGIN")
    set(CMAKE_INSTALL_RPATH "$ORIGIN")
endif()

add_executable(${PROJECT_NAME}
    src/main.cpp
    include/ccd_api.h
    src/core/DeviceController.h
    src/core/DeviceController.cpp
    src/ui/MainWindow.h
    src/ui/MainWindow.cpp
    resources/resources.qrc
)

target_include_directories(${PROJECT_NAME} PRIVATE
    "${CMAKE_SOURCE_DIR}/include"
    "${CMAKE_SOURCE_DIR}/src"
)

target_link_libraries(${PROJECT_NAME} PRIVATE Qt5::Widgets Qt5::Svg)
if(WIN32)
    target_link_libraries(${PROJECT_NAME} PRIVATE dwmapi)
endif()
if(UNIX)
    target_link_libraries(${PROJECT_NAME} PRIVATE dl)
endif()

add_custom_command(TARGET ${PROJECT_NAME} POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_directory
    "${CMAKE_SOURCE_DIR}/libs/${PLATFORM_DIR}"
    "${OUT_DIR}"
    COMMENT "Copying driver libraries to ${OUT_DIR}"
)