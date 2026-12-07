# Umi-OCR Win7 x64 离线包

Umi-OCR 2.1.5 的 Windows 7 SP1 x64 CPU 离线发行包。仅使用 PP-OCRv6 medium 检测和识别。计划发行的离线 ZIP 包含启动器、Python、Qt、模型、字体和测试文书，可完整解压后启动。

## 下载和使用

1. 新仓库暂未提供重新打包的离线 ZIP；构建方式见 [构建说明](docs/build.md)，后续发行资产以本仓库 [Releases](https://github.com/Grinch27/Umi-OCR_on_Windows7/releases) 为准。
2. 目标系统为 Windows 7 SP1 x64，v6 引擎需要支持 AVX2 的处理器。将 ZIP 完整解压到可写目录，例如 `C:\UmiOCR`，然后双击 `Umi-OCR.exe`。
3. 在「文档识别」选择 `Test\Sample.pdf`，开始识别。在生成的双层 PDF 中搜索「示0101民初1234号」或「18320.50元」，再试复制一行。

默认 2 个 CPU 线程、300 DPI、检测最长边 2880，并保留空白页。双层 PDF 另存为新文件，追加不可见文字层。若启动时提示缺少 Universal CRT，参见[离线使用说明](docs/offline-readme-zh-CN.txt)中的备用更新步骤。

## 版本和验证

Linux 离线测试处理 30 页，渲染像素、原始压缩图像流和页面内容流通过对照。Windows x64 OCR 引擎通过 PE 静态检查。上述为迁移前的历史测试记录，不代表新仓库已经完成整包构建或验收。

- [验收报告](docs/verification.md)
- [构建和源码恢复](docs/build.md)
- [组件版本和上游 SHA-256](docs/build-info.txt)
- [第三方组件声明](licenses/THIRD-PARTY-NOTICES.txt)
