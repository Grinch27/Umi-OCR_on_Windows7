# Target Win7 SP1 x64 and AVX2. Verify UCRT-free static toolchain linkage.
# Retain pipe behavior and supported image formats. Test actual OCR before distribution.
cmake_minimum_required(VERSION 3.20)
project(Win7PaddleOcrNcnn LANGUAGES CXX)

if(MINGW)
    execute_process(COMMAND "${CMAKE_CXX_COMPILER}" -print-file-name=libgomp.a
        OUTPUT_VARIABLE OCR_STATIC_GOMP OUTPUT_STRIP_TRAILING_WHITESPACE
        COMMAND_ERROR_IS_FATAL ANY)
    if(NOT EXISTS "${OCR_STATIC_GOMP}")
        message(FATAL_ERROR "MinGW-w64 static libgomp.a is required")
    endif()
    set(OpenMP_gomp_LIBRARY "${OCR_STATIC_GOMP}" CACHE FILEPATH "Static GCC OpenMP runtime" FORCE)
endif()

find_package(ncnn CONFIG REQUIRED)
find_package(OpenMP REQUIRED)

# Link the installed OpenCV subset. Its full CMake export also references
# disabled modules and libraries that the OCR executable never uses.
set(OCR_OPENCV_ROOT "" CACHE PATH "OpenCV 4.11 static installation used for OCR")
if(NOT EXISTS "${OCR_OPENCV_ROOT}/include/opencv4/opencv2/core.hpp")
    message(FATAL_ERROR "Set OCR_OPENCV_ROOT to the installed static OpenCV subset")
endif()
set(OPENCV_OCR_LIBRARIES)
foreach(component imgcodecs imgproc core)
    list(APPEND OPENCV_OCR_LIBRARIES "${OCR_OPENCV_ROOT}/lib/libopencv_${component}4110.a")
endforeach()
foreach(codec libjpeg-turbo libwebp libpng libtiff zlib)
    list(APPEND OPENCV_OCR_LIBRARIES "${OCR_OPENCV_ROOT}/lib/opencv4/3rdparty/lib${codec}.a")
endforeach()

set(ENGINE_SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src")
add_executable(ppocr_ocr_cpu
    "${ENGINE_SOURCE}/main.cpp"
    "${ENGINE_SOURCE}/db_net.cpp"
    "${ENGINE_SOURCE}/angle_net.cpp"
    "${ENGINE_SOURCE}/crnn_net.cpp"
    "${ENGINE_SOURCE}/ocr_engine.cpp"
    "${ENGINE_SOURCE}/utils.cpp"
    "${ENGINE_SOURCE}/3rdparty/clipper2/clipper.engine.cpp"
    "${ENGINE_SOURCE}/3rdparty/clipper2/clipper.offset.cpp"
    "${ENGINE_SOURCE}/3rdparty/clipper2/clipper.rectclip.cpp"
)
target_compile_features(ppocr_ocr_cpu PRIVATE cxx_std_17)
target_include_directories(ppocr_ocr_cpu PRIVATE "${ENGINE_SOURCE}" "${ENGINE_SOURCE}/3rdparty"
    "${OCR_OPENCV_ROOT}/include/opencv4")
target_link_libraries(ppocr_ocr_cpu PRIVATE ncnn ${OPENCV_OCR_LIBRARIES} OpenMP::OpenMP_CXX)
if(MINGW)
    target_link_libraries(ppocr_ocr_cpu PRIVATE winpthread ws2_32)
    target_link_options(ppocr_ocr_cpu PRIVATE -static -static-libgcc -static-libstdc++
        -Wl,--major-subsystem-version,6,--minor-subsystem-version,1 -Wl,--gc-sections)
endif()
