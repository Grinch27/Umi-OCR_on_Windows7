# Umi-OCR Win7 x64 离线包

Umi-OCR 2.1.5 的 Windows 7 SP1 x64 CPU 离线发行包。仅使用 PP-OCRv6，分别构建 medium、small、tiny 三个独立 CPU 离线版本，每个 ZIP 仅含所选型号的 DET/REC 及对应字典、共用方向分类模型。候选离线 ZIP 包含启动器、Python、Qt、模型、字体和测试文书，可完整解压后启动。

## 下载和使用

1. 最新三个工程候选 ZIP 已由 [Run 47984445823](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823) 同 Run 构建及源码分离。可下载 [三个独立运行 ZIP](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16134013038) 和 [共用源码候选](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16133903235)。候选包不是正式 Release；Win7 实机及再分发条件仍待确认。正式发行以本仓库 [Releases](https://github.com/Grinch27/Umi-OCR_on_Windows7/releases) 为准。
2. 目标系统为 Windows 7 SP1 x64，测试机须具备 AVX2、F16C、FMA（当前 ncnn 编译参数），操作系统须支持 AVX 状态，并具备 KB2533623 所提供的 DLL 加载 API、KB2999226 或等效 UCRT 更新及兼容显示驱动。分别将每个型号 ZIP 完整解压到独立可写目录，例如 `C:\UmiOCR\medium`，断开网络后双击 `Umi-OCR.exe`。
3. 在「文档识别」选择 `Test\Sample.pdf`，以默认参数开始识别。在生成的双层 PDF 中搜索「中华人民共和国」，再试复制一行并核对页面。medium、small、tiny 分别执行；任一失败请记录型号、系统更新状态、CPU、图形后端和实际错误。

默认 2 个 CPU 线程、300 DPI、检测最长边 2880，并保留空白页。双层 PDF 另存为新文件，追加不可见文字层。系统更新不随候选包自动安装；所需更新应预先从微软官方来源取得。参见[离线使用说明](docs/offline-readme-zh-CN.txt)及[实机验收入口](docs/distribution.md)。

## 版本和验证

Linux 离线测试处理 30 页，渲染像素、原始压缩图像流和页面内容流通过对照。Windows x64 OCR 引擎通过 PE 静态检查。上述为迁移前的历史测试记录。新仓库 Run 47979741911 已完成三型号组包，随包 Python 3.8.10、PyMuPDF 1.24.11、Qt 5.15.2 导入，英文和中文样本 CPU OCR，以及 Qt 离屏 OpenGL 上下文诊断均通过。详见 [证据 Artifact](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47979741911/artifacts/16131873247)。随后 [Run 47984298469](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984298469) 证明源码分离后每型号 1914 个运行文件内容不变，三个新 ZIP 的独立 GUI 主窗口及真实 OCR、Layered PDF 均通过。现代 Windows Runner 的结果不等同于 Win7 GUI 或双层 PDF 实机验收。

最新正式构建五个 Job 全部通过，三个型号真实 GUI 主窗口均正常响应。[Run 47986767199](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47986767199) 已对新引擎三个独立运行包完成真实 OCR/Layered PDF 验证，每型号 1914 个运行文件与同 Run 原始候选一致。详见 [最新验证证据](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47986767199/artifacts/16134427942)。现代 Windows 验证通过，Win7 实机及公开再分发资格仍未确认。

- [发行候选、对应源码与 Win7 实机入口](docs/distribution.md)
- [验收报告](docs/verification.md)
- [构建和源码恢复](docs/build.md)
- [历史构建记录（非当前候选散列）](docs/build-info.txt)
- [通知审查材料及发行条件](docs/notice-candidates/README.md)
- [第三方组件声明](licenses/THIRD-PARTY-NOTICES.txt)
