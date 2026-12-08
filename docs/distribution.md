# 发行候选、对应源码与 Win7 实机入口

## 当前优先工程候选（非正式 Release）

- [最新同 Run 三个独立运行 ZIP](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16134013038)
- [最新共用对应源码候选](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16133903235)
- [最新组包及许可证清单](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16133803372)
- [最新 GUI 证据](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16133879104)
- [最新 OCR/PDF 证据](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47986767199/artifacts/16134427942)

medium / small / tiny 分别为 122585704、93031488、83650926 bytes。各 ZIP 独立运行，不依赖源码资产。Win7 实机及公开再分发资格仍待确认。以下旧候选仅供追溯。

## 历史工程候选（旧引擎）

- [源码分离运行包（medium / small / tiny）](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47983318033/artifacts/16133538480)
- [对应源码候选及 SHA256SUMS.txt](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47983318033/artifacts/16133791095)
- [源码与官方 Wheel 比对证据](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47983318033/artifacts/16133344040)
- [运行文件逐项比较与真实 OCR/PDF 验证](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984298469/artifacts/16134605465)
- [独立 GUI 启动证据](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984298469/artifacts/16132459471)

三个运行 ZIP 分别为 121926372、92372305、82991894 字节。每个 ZIP 单独运行，无须下载源码资产。新旧候选每型号 1914 个非 Licenses/、非根目录中文说明的文件内容 SHA-256 全部一致。现代 Windows Runner 的 GUI 主窗口及实际 300 DPI OCR、Layered PDF、Unicode、图像保留测试均通过。尚无新包 Win7 实机结果。

## 来源与许可证边界

Qt 5.15.2 全量官方源码、PySide2/Shiboken2 5.15.2.1 官方源码及 Avafly v0.3.1 源码均已实际下载并归档。实际候选包每型号 101 个纳入比较的 DLL/PYD 与固定官方 Wheel 的同名文件内容 SHA-256 匹配。该比对不是对整个 Wheel 的每个文件的证明，也不代表完整的构建配置或再分发权利已经确认。

- Qt 源码：qt-everywhere-src-5.15.2.tar.xz，SHA-256 3a530d1b243b5dec00bc54937455471aaa3e56849d2593edb8ded07228202240。
- PySide 源码：pyside-setup-opensource-src-5.15.2.1.tar.gz，SHA-256 91e78e4e3b31ebb0053c2e4f1029703e578615695450c0dd03072248d713b391。归档内根目录名为 5.15.2。
- PySide2 官方 Windows amd64 Wheel SHA-256 af6b263fe63ba6dea7eaebae80aa7b291491fe66f4f0057c0aafe780cc83da9d。
- shiboken2 官方 Windows amd64 Wheel SHA-256 a0d0fdeb12b72c8af349b9642ccc67afd783dca449309f45e78cda50272fd6b7。

实际 Qt 5.15.2 源码文件清单存在 qtlottie/LICENSE.GPL3、qtlottie/LICENSE.GPL3-EXCEPT、qtquicktimeline/LICENSE.GPL2、qtquicktimeline/LICENSE.GPL3、qtvirtualkeyboard/LICENSE.GPL3，未见这三个模块根目录的 LGPL 文件。运行包中也确有对应插件 DLL。不能统一宣称全套 Qt 都是 LGPL。需按具体源码头部、模块使用/分发关系及适用 GPL 条款确认，未确认前不公开发行，也不无依据删除模块。Qt PDF/PDFium 源码及许可证存在于 qtwebengine，不能仅提供 qtbase。新 staging 工作流从固定源码归档提取相关实际许可证文本到运行 ZIP 的 Licenses/Qt-Notices；该流程已在 Run 47984445823 成功，最新许可证清单包含 77 个路径；完整第三方归属通知仍待确认。

Microsoft CRT DLL 包括 msvcp140、vcruntime140、ucrtbase 等，其中部分与官方 Qt Wheel 匹配。根据 [Microsoft Redistribute Visual C++ Files](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files)，分发须符合 Visual Studio 软件许可及相应 REDIST 清单；Wheel 匹配不能证明当前发行者具备再分发资格。未附带 KB2999226 MSU。不得以最新版不支持 Win7 的 VC Runtime 替换历史兼容库。

Avafly v0.3.1 [源码及 Release](https://github.com/Avafly/PaddleOCR-ncnn-CPP/releases/tag/v0.3.1)：
- 模型归档 archive.tar.gz SHA-256 42f2cec80213da64a6355afc8798755cb20d0197b28fffec0cb02ef363a49fc7。
- 源码归档 SHA-256 22d034ca0dc0d9056902fb4340891284dea42a8025c50aa1680510f4505a5f78。
- 上游 README 明确 Release 包含模型与测试资源，并提及 PNNX 转换、FP16 配置和 v6 三个型号。7 个原 PaddlePaddle 模型卡声明 Apache-2.0；本项目直接复用转换后的权重，不自行转换或量化，仅按型号选择对应文件并配置引擎。
- 源码归档清单未发现明确的逐模型转换脚本或完整转换参数记录。Avafly MIT 源码许可证不能自动证明所有转换权重的许可；仍需厘清来源版本、转换修改及适用通知。

源码分离不改变 AGPL、GPL、LGPL、Apache-2.0、MIT、OFL 等适用义务。对应源码归档目前仍是工程候选。须确认实际运行库的适用许可证、源码与构建脚本对应性、完整版权/第三方通知及微软运行库再分发资格。未满足前不发布正式公开 Release。

## Win7 SP1 x64 实机验收

目标机为 Win7 SP1 x64，CPU 与操作系统须支持 AVX/AVX2；`tools/build-win7.sh` 的 ncnn 编译还显式启用 F16C/FMA，按三者均具备准备测试机（尚未对每条指令的实际执行路径做验证）。使用兼容显示驱动，并满足以下系统运行依赖：

- [Python 3.8 Windows 文档](https://docs.python.org/id/3.8/using/windows.html#the-embeddable-package) 明确 Win7 需要 KB2533623 所提供的 DLL 加载功能；若已由后续更新提供等效 API，无需强制安装旧补丁。`AddDllDirectory`、`SetDefaultDllDirectories` 的 Win7 适用条件见 [Microsoft API 文档](https://learn.microsoft.com/en-us/windows/win32/api/libloaderapi/nf-libloaderapi-adddlldirectory)。
- [Microsoft UCRT 部署说明](https://learn.microsoft.com/en-us/cpp/windows/universal-crt-deployment) 推荐系统级 UCRT（初始更新 KB2999226）；Win7 的应用本地 UCRT 需要对应 APISet 转发 DLL，不能仅凭 shiboken2 子目录存在 ucrtbase.dll 判定可在无系统 UCRT 的 Win7 上启动。Windows 10/11 始终使用系统 UCRT，故现代 Runner 测试不能覆盖这一差异。现有候选不自动安装系统更新。
- [Qt 5.15 支持平台](https://doc.qt.io/archives/qt-5.15/supported-platforms.html) 包含 Win7；Qt Quick 2 仍需适用的 OpenGL ES 2.0、ANGLE/DirectX 或替代渲染后端。保留现有自动后端逻辑，真实图形环境仍待验收。

先选择本文顶部最新候选运行 ZIP：

1. 解压外层 Artifact，再单独完整解压所选型号 ZIP 到普通用户可写目录，例如 C:\UmiOCR。
2. 断开网络后双击 Umi-OCR.exe，确认主窗口完整显示且可操作。
3. 文档识别中打开 Test\Sample.pdf，以默认 2 线程、300 DPI、2880 开始识别。
4. 用目标 PDF 阅读器打开输出 layered.pdf，搜索“中华人民共和国”，复制并确认文字，观察页面与原件一致。
5. 如失败记录型号、Win7 SP1/CPU、启动错误原文及 Umi-OCR 日志；如出现 OpenGL 错误，优先记录默认后端结果，不先强制 software 或安装未经确认的组件。

Win7 实机不具备时只能标记待验收，不能将 Windows 2025 Runner 结果冒充 Win7 验收。

## 2026-12-08 UTC：可选 Qt 模块与再分发条件补充

[Run 47985508731](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47985508731) 在固定 medium 源码分离候选包的临时副本上，扫描 171 个应用文件及 560 个其他 Qt QML 文件，对 Qt.labs.lottieqt、QtQuick.Timeline、QtQuick.VirtualKeyboard 及相关类型、环境变量做文本查找，均未发现匹配。三个待隔离模块分别有 3、3、9 个文件。原始及移出三目录后的副本均观察到正常响应的 Umi-OCR v2.1.5 主窗口，记录到各 73 个候选包路径内加载模块，均未加载上述三个插件。证据：[Artifact 16133678934](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47985508731/artifacts/16133678934)，SHA-256 935ffe9bffa1276c2dbaa4e72747555944c98eae934397e21c867721f058ed8a。

这支持后续测试最小删除的方向，但不能证明运行时所有可达功能都不依赖这些模块。原始正式运行包保持不变；若实施裁减，应对新候选验证关键 GUI 页面、系统输入法、OCR/文档识别及 PDF 输出，不仅比较主窗口标题。裁减不能替代剩余组件的发行义务。

历史 medium 的 19 个较窄范围 CRT 匹配实例（最新完整口径为下文 23 个）：
- CPython runtime 内 vcruntime140.dll 和 vcruntime140_1.dll：14.28.29913.0（2 个）。
- PySide2 和 shiboken2 内 concrt140、msvcp140、msvcp140_1、msvcp140_2、msvcp140_codecvt_ids、vcomp140、vcruntime140、vcruntime140_1：14.24.28127.4（16 个）。
- shiboken2 内 ucrtbase.dll：10.0.14393.795（1 个）。

按 [VS 2019 REDIST 清单](https://learn.microsoft.com/en-us/visualstudio/releases/2019/redistribution)、[VS Community 2019 许可条款](https://visualstudio.microsoft.com/license-terms/mlt031819/) 和 [Microsoft CRT 再分发说明](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files) 核对实际发行者资格、文件适用版本及条件；文件版本和官方 Wheel 匹配不能代替资格证明。保持当前运行候选，若无再分发资格，可研究由用户在自己授权环境获取固定上游运行时并执行离线组包，或使用由用户单独取得的兼容 CRT（后一方案需要重新验证且不等同当前完整自包含运行包）。

Qt 完整源码中还存在 qt_attribution.json，例如 qtbase 40 个、qtwebengine 6 个、qtvirtualkeyboard 4 个。正式发行应依据实际编译启用的第三方组件及许可证清单处理版权声明，不能只依赖模块根目录 LICENSE 和 PDFium/LICENSE。对应源码须包含适用构建/安装脚本与修改内容；同一下载位置独立提供源码归档可作为 GPLv3/AGPLv3 网络分发方式的一部分，但不自动满足全部条件（参见 [GPLv3 第 6 节](https://www.gnu.org/licenses/gpl-3.0.html) 及 [GNU FAQ](https://www.gnu.org/licenses/gpl-faq.html)）。MIT 上游项目与 GPLv3/AGPLv3 组件共存不是自动禁止，也不能据此把整个二进制发行物声明为仅 MIT。原 MIT 版权保留，具体组合和分发适用条款需明确。

工程候选名称或 Artifact 而非 Release 的形式，本身不豁免分发义务；可访问范围及实际分发权利须确认。不要将上述候选视为已获公开再分发许可。

## 2026-12-08 UTC：正式同 Run 构建及新引擎验收

[Run 47984445823](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823)（构建 Commit `a4c06ba0b695359f355d9c35fd8469ce77646c9c`）的 model-inputs、engine、packages、source-separated / sources、source-separated / gui 五个 Job 全部成功。正式构建使用同一次 Run 的输入，不依赖历史 Run。

最新候选：
- [三个独立运行 ZIP](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16134013038)
- [共用对应源码候选](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16133903235)
- [组包及许可证清单](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16133803372)
- [三个 GUI 启动证据](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16133879104)
- [新引擎真实 OCR/PDF 验证](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47986767199/artifacts/16134427942)

| 型号 | ZIP bytes | SHA-256 |
|---|---:|---|
| medium | 122585704 | d3fc140a517e8ec7911653343e38531299ea0f786ce50853626a2dc3c1693fc8 |
| small | 93031488 | a9e28c469611a1ca9189f691ae5cda31b092da219e3173115ce270fb5836ef00 |
| tiny | 83650926 | 92959f486bf962a9a51af013b0f34a45b73cba9c8ae6d3dcabbf7bc61eb1bc98 |

实际下载运行 Artifact 并复算外层及三个内部 ZIP SHA-256 与构建记录一致。对应源码 Artifact 为 833237087 bytes，外层 SHA-256 为 5bd4e71bb8095707981220c2e9cbbbf245ea613f012ac5bb7f9f287a912c9462；内部 Corresponding-Sources-candidate.zip 的构建日志 SHA-256 为 d1799169ad6463fb668ef454afd7f6eedf16081b2a89754506d0edb68aedc1ec。GitHub 下载工具的单 Artifact 512 MiB 限制阻止了本轮独立下载整个源码归档，未宣称独立复算其内容。已下载并复算组包证据、GUI 证据和 PDF 证据。

[Run 47986767199](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47986767199)（验证 Commit `4a803c3ca9c8a80e961289de5c0453d32433dced`）的 layered Job 147209004188 成功；三个型号各 1914 个运行文件与同 Run 原始包完全一致（排除 Licenses 和根中文说明）。新引擎 SHA-256 为 74a1087b2b697d0606b82eba672d2b1421f02b8f175d9cfa42337aa61bd2d784。三型号实际 OCR、300 DPI Layered PDF、中文搜索、原页面内容流、144 DPI 像素、原已压缩图像流、非嵌入 Identity-H/ToUnicode 文字层及 Unicode 补充平面通过。输出分别为 12546、12531、12544 bytes，合成 Unicode 输出各 1553 bytes。正式 PDF Writer 不变。GUI 已由正式 Run 验证，独立验证的 GUI Job 在 push 时按设计跳过。均为现代 Windows 实测，Win7 实机未验收。

最新 staging 清单确认每型号 101 个纳入比对的 Qt/PySide 原生文件匹配固定官方 Wheel；新增 Qt-Notices 含 77 个许可证路径，包括 PDFium/LICENSE。该清单不等于完整实际第三方归属通知或对应构建配置证明。PyMuPDF/MuPDF 对应固定源码列入 source-inventory.json。进一步核对 [PyMuPDF 1.24.11 固定标签 setup.py](https://github.com/pymupdf/PyMuPDF/blob/1.24.11/setup.py)：默认 MuPDF 下载 URL 正是 mupdf-1.24.10-source.tar.gz，支持使用本地 mupdf.tgz 或 PYMUPDF_SETUP_MUPDF_BUILD 指定源码，并包含 Windows 构建入口。这支持版本级对应关系，但仍需确认实际 Wheel 构建配置、修改、完整源码、构建脚本及适用 AGPL 分发条件。

CRT 补充：直接检查最新 medium ZIP 中的实际 DLL 文件，按 vcruntime/msvcp/concrt/vcamp/vccorlib/vcomp/ucrtbase 文件名识别出 23 个实例。此前 19 个是较窄的匹配范围，另有 PySide2 和 shiboken2 各一份 vcamp140.dll、vccorlib140.dll；四份的 PE 固定文件版本均为 14.24.28127.4。当前计数为 runtime 14.28.29913.0（2）、PySide2/shiboken2 14.24.28127.4（20）、ucrtbase 10.0.14393.795（1）。这些文件存在不表示已确定全部为运行所需；也不表示发行者已具备再分发资格。VS2019 REDIST 对 VC/redist 目录中的非例外未修改文件提供有条件分发许可；实际文件来源及发行者许可证仍需确认，不能把文件名匹配视为资格证明。参考 [Microsoft DLL 说明](https://learn.microsoft.com/en-us/cpp/windows/determining-which-dlls-to-redistribute) 和 [VS2019 REDIST 清单](https://learn.microsoft.com/en-us/visualstudio/releases/2019/redistribution)。

不裁减可选 Qt 模块、不替换 CRT、不重新编译已成功的引擎。正式 Release 仍受 Win7 实机、实际发行资格、Qt/PDFium 通知、对应源码完整性及模型转换来源约束。工程候选不能作为已获公开分发许可的发行物。

## 2026-12-08 UTC：最新候选 PE 静态导入及源码归属专项

[Run 48012281348](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48012281348)（Commit `6e02f74b9e8942c307531bd2263cc4ede26d5c19`，Job 147292835113 success）直接复用 Run 47984445823 的运行和源码 Artifact，无重新编译或组包。medium ZIP 122585704 bytes、SHA-256 d3fc140a517e8ec7911653343e38531299ea0f786ce50853626a2dc3c1693fc8；内部 Corresponding-Sources-candidate.zip 833236258 bytes、SHA-256 d1799169ad6463fb668ef454afd7f6eedf16081b2a89754506d0edb68aedc1ec，均在 Runner 复算且与原 SHA256SUMS.txt 一致。固定 Qt 源码 SHA-256 检查通过。因此此前无法由 Chat 独立下载大源码 Artifact 的验证缺口已在 Runner 层解决；不声称已独立复算外层 833237087 bytes Artifact ZIP。

[证据 Artifact 16146535861](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48012281348/artifacts/16146535861)：452852 bytes，SHA-256 c9105931d5d4e343401e0b1c041765ebb2d391b2b889ec02330999f1ac518299，已实际下载、ZIP 完整性检查及独立散列复算。

- pefile 返回 149 个 PE 记录，0 个捕获异常，1312 个普通 DLL 导入映射及 2 个延迟 DLL 导入映射。有限 API 名称筛查 0 命中，但 _mupdf.pyd 与 QtGui.pyd 各有 23 条解析警告（含导入数量上限、ILT/IAT 和导入目录解析错误），不能认定导入表完整。两份 msvcp140.dll 的延迟导入指向 CONCRT140.dll。
- 进一步直接读取 pe-imports.json，两份 vccorlib140.dll 普通导入包含 WinRT APISet、RoInitialize 和 WindowsCreateString（微软文档最低支持 Win8）。已解析记录未发现其他文件普通或延迟导入 vccorlib140.dll；由于存在解析警告和动态加载可能，不证明该 DLL 完全未使用，保留原 CRT。参考 [RoInitialize](https://learn.microsoft.com/windows/win32/api/roapi/nf-roapi-roinitialize) 和 [WindowsCreateString](https://learn.microsoft.com/en-us/windows/win32/api/winstring/nf-winstring-windowscreatestring)。
- python38.dll、Qt5Core.dll、Qt5Gui.dll、Qt5Pdf.dll、mupdfcpp64.dll 与 ppocr_ocr_cpu.exe 均导入 GetProcAddress；有限静态 API 筛查无法涵盖动态解析。实际 UCRT APISet 导入进一步支持前文的系统更新前提。
- 实际运行包有 Qt5Pdf.dll、Qt5PdfWidgets.dll；PE 文件名清单未见 WebEngine DLL。固定 Qt 5.15.2 上游 [pdf/configure.json](https://github.com/qt/qtwebengine/blob/v5.15.2/src/pdf/configure.json) 与 [pdf/gn_run.pro](https://github.com/qt/qtwebengine/blob/v5.15.2/src/pdf/gn_run.pro) 证明 QtPdf 有独立 GN/Ninja 目标，pdf-v8 默认不自动检测、XFA 依赖 V8。不能将整个 Chromium 源码树视为实际 QtPdf 链接组件，Wheel 实际构建配置待确认。
- Qt 源码找到 80 个 qt_attribution.json 文件，其中 44 个严格 JSON 解析成功、36 个失败：35 个 Invalid control character，1 个 qttools/tests/manual/qtattributionsscanner/data/qt_attribution.json 的 Invalid escape。此项尚未完整提取，不能因 Job success 视作通过。当前 1333 个按文件名开头筛选的许可证路径、69 个 LicenseFile 引用中 44 个命中索引；其余 25 个不能据此判断缺失（例如 README.TXT、KHRONOS_LICENSE.txt、MIT_LICENSE.txt 不满足索引前缀规则）。后续需容错解析并依据所有 tar 成员路径解析引用，区分测试夹具与实际运行库。
- 已取得 PDFium/LICENSE 实际文本，SHA-256 76621fcfb65adfd6602b700708b74c8e20f3325b32f1a54bec83a5cf7c679f53；记录 104 个候选构建配置路径，但尚未证明 Wheel 实际启用的第三方组件。完整归属通知及发行资格仍未确认。

本轮未修改候选二进制、GUI、OCR 模型、CRT 或 PDF Writer，未发行 Release。下一步只修复专项证据提取的实际缺口；不重复正式构建，也不把 PE 静态扫描当作 Win7 实机验收。

## 2026-12-08 UTC：PE 解析收敛及 Qt 归属提取修复

[Run 48013612074](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48013612074)（Commit `c8dde6b238be83e76dd545bd9e3319f63d00ce5f`，Job 147297211536 success）复用原147个PE记录，仅重新解析两个曾触及pefile导入计数保护上限的PYD。证据 [Artifact 16146477053](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48013612074/artifacts/16146477053)，2422084 bytes，SHA-256 2f4a3d5e056cbcb88411e5bde1b08967bd14cb4a49700bb3ea9cb45142a1f334；已下载并复算散列、ZIP完整性通过。

- 提高pefile.MAX_IMPORT_SYMBOLS至100000后，_mupdf.pyd普通导入符号由6934增至7118，QtGui.pyd由4237增至4703，两者警告均由23降至0，延迟导入目录大小均为0。149个PE记录无解析警告。
- GNU objdump -p两次均退出0。Run中DLL集合为空是Python正则表达式多余反斜杠所致。本轮直接读取两份已有objdump输出，按普通导入表的DLL和符号多重集合比对：_mupdf.pyd 10个DLL/7118个符号，QtGui.pyd 12个DLL/4703个符号，双方完全一致，缺失和多余均0。修复工作流正则表达式的提交 `2562e0e42ef8b74fb8f4cd4ed84e8dbbc5acdbf6` 使用[skip ci]，避免为已完成的本地交叉分析重复运行整个专项。修正后的工作流未重新执行。
- 12个有限WinRT API筛查命中均来自两份vccorlib140.dll（各6个）；149个记录中没有其他文件的普通/延迟vccorlib140.dll导入。静态依赖证据不覆盖所有动态加载或实际Win7执行路径；保留CRT及运行包。
- Qt源码80个归属文件中44个严格JSON解析成功，35个strict=False容错成功，剩余1个为qttools/tests/manual/qtattributionsscanner/data/qt_attribution.json的Invalid escape测试数据。79个解析成功文件包含150个组件条目；初步候选72个（qtbase 63、qtvirtualkeyboard 4、qtimageformats 2、qtdeclarative/qtquickcontrols2/qtsvg各1），其余78个在初步范围外。候选集还包含其他平台代码，非实际Windows Wheel组件清单。
- 完整317973个普通tar文件成员路径中141个LicenseFile引用全部存在，123个不同路径的许可证文本已提取；原前缀索引只能命中87个引用。实际QtWebEngine的6个qt_attribution.json均为examples，不覆盖PDFium依赖。
- 固定Qt 5.15.2源码 [qtpdf.gni](https://github.com/qt/qtwebengine/blob/v5.15.2/src/pdf/qtpdf.gni) 指向 //third_party/pdfium。固定标签 [PDFium BUILD.gn](https://github.com/qt/qtwebengine-chromium/blob/v5.15.2/chromium/third_party/pdfium/BUILD.gn)、[fxcodec](https://github.com/qt/qtwebengine-chromium/blob/v5.15.2/chromium/third_party/pdfium/core/fxcodec/BUILD.gn)、[fxcrt](https://github.com/qt/qtwebengine-chromium/blob/v5.15.2/chromium/third_party/pdfium/core/fxcrt/BUILD.gn)、[fxge](https://github.com/qt/qtwebengine-chromium/blob/v5.15.2/chromium/third_party/pdfium/core/fxge/BUILD.gn) 和 [third_party/BUILD.gn](https://github.com/qt/qtwebengine-chromium/blob/v5.15.2/chromium/third_party/pdfium/third_party/BUILD.gn) 提供lcms2、OpenJPEG、zlib、JPEG、ICU及FreeType/渲染后端等源码依赖方向；V8、XFA、PNG/TIFF等有条件分支，实际配置及链接情况仍需确认。尚未对这些固定标签源码与已归档成员逐字节比对。优先沿实际QtPdf目标依赖收集组件许可证和版权，不无差别扫描整个Chromium。
- 实际归档中PDFium/LICENSE包含BSD条款与Apache-2.0文本。另有Chromium下FreeType、ICU、libjpeg_turbo、zlib、libpng等许可证路径；路径存在不证明实际链接或通知已经充分。

本轮不重新构建、不裁减、不改变OCR/PDF输出，不发行Release。静态PE调查可作为当前阶段完成，动态加载及Win7实机仍待验收；归属提取技术缺陷已收敛，但实际Wheel构建配置、完整第三方通知、对应源码及发行者资格仍为发行前置条件。

## 2026-12-08 UTC：实际 Qt 运行组件与通知候选准备

实际重新读取 Run 47984445823 / Artifact 16134013038 内的 medium ZIP，内部 SHA-256 与原记录一致。PySide2/_config.py 的 built_modules 有45项，构建时间 2022-01-07T13:16:52+00:00；shiboken2/_config.py 为 2022-01-07T13:13:47+00:00，均为5.15.2.1。built_modules 包含未实际分发的 WebEngine 等模块，不能作为分发清单。实际有14个 Qt5 DLL、10个 imageformats 插件、qwindows.dll 及 libEGL.dll/libGLESv2.dll，未见 qsqlite.dll；未在当前包找到完整 Qt/PDFium GN、qmake 构建配置记录。Qt5Pdf.dll 为4474136 bytes，SHA-256 fd9e0abdbfc06223bbe1382d3d40976fe4a349854c09ceebef7db257bee0dc90，存在 OpenJPEG、libpng、zlib 诊断字符串和 FREETYPE_PROPERTIES；未匹配 V8/XFA 标识不能证明功能未启用。已有 PE 导入证据未发现独立 OpenJPEG/libpng DLL。以上不能完整恢复静态链接组件。

复用 [Run 48013612074 / Artifact 16146477053](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48013612074/artifacts/16146477053) 在 Chat 本地生成 Qt/PDFium 通知准备候选（qt-pdfium-notice-candidate-r15.zip，115721 bytes，SHA-256 e0e140f12faf343e02b35e593ada0fe240b8ca8a9d20a870e1b20efab4d3b146）。72项保留审查索引：11项有相关运行文件证据但不证明具体链接，50项继续作为源码候选，10项平台专用及1项未见SQLite插件暂缓。61项候选引用55份不同许可证文本，附PDFium根许可证共56份，每份UTF-8文本复算均匹配来源散列。4项原归属未指定LicenseFile，声明Public Domain，保留其元数据。候选包在Chat交付，未提交或加入运行ZIP，不是最终通知；PDFium GN相关组件许可证仍需补充，平台暂缓也不是法律排除结论。

下一步优先实际发行条件：以独立 Win7 SP1 x64 测试机分别对三个既有候选执行断网GUI启动、默认300 DPI真实文档识别、中文搜索/复制及页面核对，记录CPU、系统更新、图形后端及错误。发行者须确认适用微软运行库再分发权利及版本/文件范围，不要求提供许可证密钥或账户凭据。Qt/PDFium 对应源码、适用构建脚本及实际第三方通知，PyMuPDF/MuPDF 对应源码及 AGPL 条件、Avafly 转换模型来源和修改通知仍需确认；不以候选包名称、现代Windows通过或源文件存在代替发行资格。README及仓库离线说明统一部署条件；已经构建的运行ZIP内旧说明未重新组包。

本轮无正式构建、无运行文件修改、无正式Release。

## 2026-12-08 UTC：PDFium 重点通知及模型来源候选

[Run 48017217131](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48017217131)（Workflow 445213377、Job 147309092026 success、Commit `914260755430822e1a5e6414845fc0ef22abb8d8`）仅下载既有对应源码 Artifact，提取45个Qt源文件：25个许可证/归属资料、20个构建或头文件，全部26个明确要求的路径均在归档找到（missing_exact为空）。[Artifact 16147926626](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48017217131/artifacts/16147926626) 为201317 bytes，SHA-256 7a82a2b23b2393ad4b9b80f709aa3c690ae6413d2c344ea21a33031a27badbe2；本地下载后ZIP完整性、45项索引散列均匹配。实际归档的8个PDFium GN文件Git blob散列与前轮读取的v5.15.2固定标签一致。未编译Qt、未重新组包。

实际来源：PDFium内部lcms（头文件2.9rc3、MIT）、libopenjpeg20（BSD双条款）、agg23（2.3、原版权许可）、libtiff（原Leffler/SGI许可）均从实际头文件取证；内部libpng16头文件标示1.6.37。Chromium外部libjpeg_turbo 2.0.1、zlib 1.2.11、ICU 65.1、FreeType revision 13c0df80dca59ce2ef3ec125b08c5b6ea485535c、Skia（README版本unknown）有独立元数据/许可证。实际Chromium third_party/BUILD.gn 的jpeg目标按系统JPEG、libjpeg-turbo或libjpeg配置选择；归档有libjpeg-turbo而无独立libjpeg目录。FreeType/Skia及XFA、V8等实际历史Wheel配置仍未确认；不以这些来源推定全部实际链接。Chat本地交付pdfium-notice-increment-r16.zip（61675 bytes，SHA-256 d18c168844a35cd899d5fd7fdd3853d104788315e742ad3f95ecd7d18aa196fb），包含25个完整资料和4个原始头部许可摘录、README及索引，补充前轮候选，不加入现有运行ZIP，非最终通知。

模型来源：[Avafly v0.3.1 README](https://github.com/Avafly/PaddleOCR-ncnn-CPP/blob/v0.3.1/README.md) 与 [MIT LICENSE](https://github.com/Avafly/PaddleOCR-ncnn-CPP/blob/v0.3.1/LICENSE) 已回读。对应源码中的72个tar成员包含推理实现与config.json（默认medium、768检测边长、fp16=false），此为Avafly演示推理配置而非模型转换参数。未发现明确转换脚本；名字中convert/export命中的文件为第三方日志转换器和clipper头文件。实际输入清单 [Artifact 16133893835](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16133893835) 包含7个所选模型param/bin和字典，未列出转换脚本；固定archive.tar.gz SHA-256 42f2cec80213da64a6355afc8798755cb20d0197b28fffec0cb02ef363a49fc7。正式构建固定commit的workflow用shutil.copy2直接复制，不在本仓库转换权重。当前7个[PaddlePaddle官方模型卡](https://huggingface.co/PaddlePaddle)（PP-OCRv6_{medium,small,tiny}_{det,rec}和PP-LCNet_x0_25_textline_ori）均声明Apache-2.0；源码MIT不自动改变原权重适用条款。按[Apache-2.0第4节](https://www.apache.org/licenses/LICENSE-2.0.html)保留适用许可、版权、修改说明及原有适用NOTICE；并不要求仅因缺少转换命令重新转换。具体转换输入revision、散列、原适用通知及上游转换权利尚待确认。

Chat本地交付model-provenance-candidate-r16.zip（7439 bytes，SHA-256 c8b5db048345884f66826bb1af819517a0e1feaadccf083f9362c197ff9c9a9d）。包含实际三个运行ZIP的21个模型/字典文件实例（16个不同文件名）散列、7个官方模型卡入口、既有Avafly和PaddleOCR许可证原文。没有在本轮重新下载转换归档进行逐字节对照；不能把历史build-info的旧param散列当作新包散列。两个本地候选包未上传仓库，不是发行许可结论。

发行前最小条件：实际三型号Win7断网GUI/OCR/PDF通过；发行者确认适用微软CRT再分发许可及实际文件范围（不提供密钥/凭据）；形成经审查的第三方通知与对应源码交付（包括适用构建、安装脚本及修改）；确认转换权重适用许可和通知。原ZIP、模型、Qt、CRT、GUI及PDF Writer不变，未发布Release。
