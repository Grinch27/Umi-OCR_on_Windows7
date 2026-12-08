# 发行候选、对应源码与 Win7 实机入口

## 当前可用工程候选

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

实际 Qt 5.15.2 源码文件清单存在 qtlottie/LICENSE.GPL3、qtlottie/LICENSE.GPL3-EXCEPT、qtquicktimeline/LICENSE.GPL2、qtquicktimeline/LICENSE.GPL3、qtvirtualkeyboard/LICENSE.GPL3，未见这三个模块根目录的 LGPL 文件。运行包中也确有对应插件 DLL。不能统一宣称全套 Qt 都是 LGPL。需按具体源码头部、模块使用/分发关系及适用 GPL 条款确认，未确认前不公开发行，也不无依据删除模块。Qt PDF/PDFium 源码及许可证存在于 qtwebengine，不能仅提供 qtbase。新 staging 工作流从固定源码归档提取相关实际许可证文本到运行 ZIP 的 Licenses/Qt-Notices；新流程运行结果待验证。

Microsoft CRT DLL 包括 msvcp140、vcruntime140、ucrtbase 等，其中部分与官方 Qt Wheel 匹配。根据 [Microsoft Redistribute Visual C++ Files](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files)，分发须符合 Visual Studio 软件许可及相应 REDIST 清单；Wheel 匹配不能证明当前发行者具备再分发资格。未附带 KB2999226 MSU。不得以最新版不支持 Win7 的 VC Runtime 替换历史兼容库。

Avafly v0.3.1 [源码及 Release](https://github.com/Avafly/PaddleOCR-ncnn-CPP/releases/tag/v0.3.1)：
- 模型归档 archive.tar.gz SHA-256 42f2cec80213da64a6355afc8798755cb20d0197b28fffec0cb02ef363a49fc7。
- 源码归档 SHA-256 22d034ca0dc0d9056902fb4340891284dea42a8025c50aa1680510f4505a5f78。
- 上游 README 明确 Release 包含模型与测试资源，并提及 PNNX 转换、FP16 配置和 v6 三个型号。7 个原 PaddlePaddle 模型卡声明 Apache-2.0；本项目直接复用转换后的权重，不自行转换或量化，仅按型号选择对应文件并配置引擎。
- 源码归档清单未发现明确的逐模型转换脚本或完整转换参数记录。Avafly MIT 源码许可证不能自动证明所有转换权重的许可；仍需厘清来源版本、转换修改及适用通知。

源码分离不改变 AGPL、GPL、LGPL、Apache-2.0、MIT、OFL 等适用义务。对应源码归档目前仍是工程候选。须确认实际运行库的适用许可证、源码与构建脚本对应性、完整版权/第三方通知及微软运行库再分发资格。未满足前不发布正式公开 Release。

## Win7 SP1 x64 实机验收

目标机必须支持 AVX2，具备必要 UCRT，使用兼容的显示驱动。先选择一个上述候选运行 ZIP：

1. 解压外层 Artifact，再单独完整解压所选型号 ZIP 到普通用户可写目录，例如 C:\UmiOCR。
2. 断开网络后双击 Umi-OCR.exe，确认主窗口完整显示且可操作。
3. 文档识别中打开 Test\Sample.pdf，以默认 2 线程、300 DPI、2880 开始识别。
4. 用目标 PDF 阅读器打开输出 layered.pdf，搜索“中华人民共和国”，复制并确认文字，观察页面与原件一致。
5. 如失败记录型号、Win7 SP1/CPU、启动错误原文及 Umi-OCR 日志；如出现 OpenGL 错误，优先记录默认后端结果，不先强制 software 或安装未经确认的组件。

Win7 实机不具备时只能标记待验收，不能将 Windows 2025 Runner 结果冒充 Win7 验收。
