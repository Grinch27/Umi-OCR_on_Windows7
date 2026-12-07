#!/usr/bin/env bash
# Test on Win7 SP1 x64 after building. Review API imports, memory and accuracy.
# Dependencies are ncnn 20241226, OpenCV 4.11.0, MinGW-w64 POSIX GCC, CMake and Ninja.
# Set OCR_BUILD_JOBS for the host; AVX2 is required by this build for the target CPU.
set -euo pipefail

if [[ $# != 4 || ! $1 == /* || ! $2 == /* || ! $3 == /* || ! $4 == /* ]]; then
  printf 'Usage: %s /abs/ncnn-source /abs/opencv-source /abs/engine-source /abs/build-dir\n' "$0" >&2
  exit 2
fi

ocr_ncnn=$1
ocr_opencv=$2
ocr_engine=$3
ocr_build=$4
ocr_jobs=${OCR_BUILD_JOBS:-3}
ocr_toolchain=$(dirname "$(realpath "$0")")/Win7Toolchain.cmake

cmake -S "$ocr_ncnn" -B "$ocr_build/ncnn" -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$ocr_toolchain" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$ocr_build/ncnn-install" \
  -DCMAKE_CXX_FLAGS='-D_WIN32_WINNT=0x0601 -DWINVER=0x0601 -mavx2 -mf16c -mfma' \
  -DNCNN_VULKAN=OFF -DNCNN_SHARED_LIB=OFF -DNCNN_AVX512=OFF -DNCNN_RUNTIME_CPU=OFF \
  -DNCNN_BUILD_TESTS=OFF -DNCNN_BUILD_BENCHMARK=OFF -DNCNN_BUILD_TOOLS=OFF \
  -DNCNN_BUILD_EXAMPLES=OFF
cmake --build "$ocr_build/ncnn" --target install --parallel "$ocr_jobs"

cmake -S "$ocr_opencv" -B "$ocr_build/opencv" -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$ocr_toolchain" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$ocr_build/opencv-install" \
  -DBUILD_LIST=core,imgproc,imgcodecs -DBUILD_SHARED_LIBS=OFF \
  -DBUILD_TESTS=OFF -DBUILD_PERF_TESTS=OFF -DBUILD_EXAMPLES=OFF -DBUILD_opencv_apps=OFF \
  -DBUILD_JAVA=OFF -DBUILD_opencv_python3=OFF -DCPU_BASELINE=SSE4_2 -DCPU_DISPATCH=AVX2 \
  -DWITH_VULKAN=OFF -DWITH_OPENCL=OFF -DWITH_IPP=OFF -DWITH_ITT=OFF \
  -DWITH_FFMPEG=OFF -DWITH_MSMF=OFF -DWITH_DSHOW=OFF -DWITH_WIN32UI=OFF \
  -DWITH_OPENEXR=OFF -DWITH_OPENJPEG=OFF -DWITH_JASPER=OFF -DWITH_AVIF=OFF \
  -DWITH_JPEG=ON -DBUILD_JPEG=ON -DWITH_PNG=ON -DBUILD_PNG=ON -DBUILD_ZLIB=ON \
  -DWITH_TIFF=ON -DBUILD_TIFF=ON -DWITH_WEBP=ON -DBUILD_WEBP=ON
cmake --build "$ocr_build/opencv" --target install --parallel "$ocr_jobs"

cmake -S "$ocr_engine" -B "$ocr_build/engine" -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$ocr_toolchain" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="$ocr_build/ncnn-install" \
  -DOCR_OPENCV_ROOT="$ocr_build/opencv-install"
cmake --build "$ocr_build/engine" --parallel "$ocr_jobs"
