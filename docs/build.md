# 恢复改动和重建 Win7 ncnn 引擎

`overlays/umi/` 包含最终离线包实际使用的 Python、QML、插件和帮助文本改动。`overlays/ncnn-engine/` 包含从 KK Du v1.2 修改的 C++ 和 CMake 文件。合并时保留固定版本上游中未修改的文件及供应的第三方库源码。当前源码分离候选将固定引擎源码、依赖源码和本项目构建快照放在独立的 `Corresponding-Sources-candidate.zip`，不再沿用历史包的 `Licenses/Sources/Win7-ncnn-engine/` 布局。

## 源码基线

| 组件 | 固定版本 | 用途 |
| --- | --- | --- |
| [Umi-OCR Rapid](https://github.com/hiroi-sora/Umi-OCR/releases/tag/v2.1.5) | `Umi-OCR_Rapid_v2.1.5.7z.exe` | Windows 启动器、应用基线和嵌入运行时 |
| [KK Du ncnn 插件](https://gitee.com/ginkdu/paddle-ocr-ncnn-cpp_plugin/releases/tag/v1.2) | v1.2 源码 | C++ 基线 |
| [Avafly PaddleOCR-ncnn-CPP](https://github.com/Avafly/PaddleOCR-ncnn-CPP/releases/tag/v0.3.1) | v0.3.1 `archive.tar.gz` | 当前 PP-OCRv6 ncnn 转换权重及字典 |
| [Tencent/ncnn](https://github.com/Tencent/ncnn/releases/tag/20241226) | `ncnn-20241226-src.tar.gz` | v6 CPU 推理静态库 |
| [OpenCV](https://github.com/opencv/opencv/tree/4.11.0) | 4.11.0 源码 | `core`、`imgproc`、`imgcodecs` 静态库 |
| [Noto Sans CJK SC](https://github.com/notofonts/noto-cjk/tree/Sans2.004) | 2.004 | 派生不可见文字层字体 |

当前固定输入及校验值以 [正式构建工作流](../.github/workflows/build-win7.yml) 和实际包内 `BuildInfo.txt` 为准；[历史 BuildInfo](build-info.txt) 仅保留 2026-11-28 的旧构建记录。最新成功构建为 [Run 47984445823](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823)，Commit `a4c06ba0b695359f355d9c35fd8469ce77646c9c`，三型号运行包及共用源码包见 [发行文档](distribution.md)。当前引擎 SHA-256 为 `74a1087b2b697d0606b82eba672d2b1421f02b8f175d9cfa42337aa61bd2d784`。

## 重建 v6 引擎

原构建使用 Debian 的 MinGW-w64 POSIX GCC 14（`msvcrt` 变体）、CMake 3.31.6 和 Ninja。在仓库根目录执行以下命令。以三个已解压的上游源码目录为输入，替换示例中的绝对路径。

```bash
repo_dir=$PWD
build_dir=$(mktemp -d)
engine_src="$build_dir/ncnn-engine"
mkdir -p "$engine_src"
cp -a /abs/paddle-ocr-ncnn-cpp_plugin-v1.2/. "$engine_src/"
cp -a "$repo_dir/overlays/ncnn-engine/." "$engine_src/"
bash "$repo_dir/tools/build-win7.sh" \
  /abs/ncnn-20241226 /abs/opencv-4.11.0 "$engine_src" "$build_dir/out"
x86_64-w64-mingw32-objdump -p "$build_dir/out/engine/ppocr_ocr_cpu.exe"
```

首版引擎为 x64、Windows 子系统 6.01，直接导入 `KERNEL32.dll`、`msvcrt.dll`、`WS2_32.dll`，延迟导入表为空。使用 AVX2 的 FP32 CPU 推理，复用上游 FP16 存储权重。重建后先核对 PE 导入，再在 Win7 上测试模型装载和实际识别。

## 应用改动和打包材料

准备独立的 Rapid 基线解压目录以及完整 ncnn 引擎源码、字体派生工具、合成测试 PDF、许可证和对应源码归档。修改应用时，将 `overlays/umi/.` 覆盖到一份独立的 Rapid 解压副本，保留其 `UmiOCR-data` 结构。上游 Rapid OCR 插件不参与本版打包。每个型号仅保留 PPOCR-ncnn-CPU 插件及对应 medium、small 或 tiny 的 DET/REC、字典、共用方向模型和运行库；移除基线中其他 OCR 插件，将重建的 `ppocr_ocr_cpu.exe` 放入 `UmiOCR-data/plugins/PPOCR-ncnn-CPU/`。如需重建字体，用 `fontTools` 和 `tools/make_search_font.py` 将原始 OTF 转换为 `UmiOCR-data/fonts/UmiOCRSearch-Regular.otf`。

保留随包的 `Licenses/`、`Test/`、`BuildInfo.txt` 和中文说明。当前候选不附带 KB2999226 MSU。现代 Windows GUI、OCR 和 Layered PDF 已验收，真实 Win7 仍待验收；详见 [验收报告](verification.md) 和 [发行文档](distribution.md)。

后续仅组包时，保留原二进制构建 Commit 对应的 `project-source.tar.gz`，另存实际组包 Commit 及执行的源码分离脚本、适用通知和说明，禁止覆盖原始构建源码。经审查的通知与完整 AGPL 文本应独立纳入 `Licenses/`，不改 Wheel RECORD 管理文件。复用 [通知审查材料](notice-candidates/README.md)，不把未审查候选直接当作正式通知。无需仅因文档或许可证补充重新编译引擎。
