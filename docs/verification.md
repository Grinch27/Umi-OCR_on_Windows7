# Umi-OCR Win7 x64 历史验证记录

2026-11-28，北京时间。以下仅记录迁移前的 v6 相关实验，不代表新仓库整包已构建或验证。历史交付件包含 Umi-OCR v2.1.5、PP-OCRv6 medium CPU 引擎与完整权重、字体、合成测试文书、中文说明、构建记录及许可证。目标设备为 Windows 7 Professional SP1 x64、Core i3-6300、8 GB RAM。

- 解压后双击 `Umi-OCR.exe`。在「文档识别」打开 `Test\Sample.pdf`，点击「开始任务」。默认在原文档目录另存双层 PDF。

## 交付和验证状态

| 验收项 | 结果 | 证据、范围及剩余事项 |
| --- | --- | --- |
| v6 medium 模型 | PASS | DET 文件 31,034,096 字节，REC 文件 38,293,100 字节，均附 `.param`。18,708 个有效字典项与官方 REC 字典顺序一致，解码字典另有 CTC 空白和空格。离线 Linux ncnn 实际载入并识别。 |
| Windows v6 CPU 引擎 | STATIC CHECK ONLY | MinGW-w64 从插件 v1.2 对应源码交叉编译，ncnn 20241226，OpenCV 4.11.0。PE x64，子系统 6.01，含 AVX2 指令。直接导入仅 `KERNEL32.dll`、`msvcrt.dll`、`WS2_32.dll`，延迟导入为空。 |
| 首启默认值 | PASS，Linux Qt | Linux 无显示 Qt 实例载入 QML，桌面热键连接在测例中替换。实际选中 `PPOCR-ncnn-CPU`，`server.enable=false`，测试网络命名空间中 TCP 监听为 0。Windows GUI 待实机。 |
| 离线 OCR 和稳定性 | PASS，Linux | 10 页合成样本重复三遍，共 30 页。完整工作队列、真模型、离线命名空间，零失败页。通过 5 页任务识别一页后取消的用例，取消后没有写出半成品。 |
| 页面和图像保留 | PASS，Linux | 30/30 页在 144 DPI 的渲染像素相同，原始图像压缩流和页面内容流保留。尺寸、方向、CropBox、MediaBox 及批注通过对照。10 页样本的书签保留。 |
| 搜索、复制和重复文字 | PASS，PyMuPDF | 最终字体下，普通及旋转页面可搜索案号主体、姓名、金额、日期。已有效索引的文本出现一次，同页剩余扫描文字也被识别。文字流使用 `3 Tr`，测试 0°、90°、180°、270° 与非零 CropBox。测试了 `㐂` 的文字写入与提取。 |
| 原文件和异常输入 | PASS，所列用例 | 源 PDF SHA-256 前后相同。输出重名时保留已有文件。合成加密 PDF 拒绝错误密码，正确密码可读取，另存件保持加密。 |
| Win7 实机 | NOT TESTED | 没有目标机。当前 Linux 环境限制 Wine 启动依赖的 Unix 套接字，Windows 进程、Win7 阅读器和 i3-6300 的实际表现待验收。 |

## 默认设置和兼容性调整

默认配置为 CPU 2 线程、300 DPI、检测最长边 2880、检测阈值 0.45、扩张比 1.4、启用文字方向分类、单栏逐行、保留空白页。可在文档页选择 400 DPI 或检测最长边 4320。

Gitee 的原始 CPU 发行包确实包含 medium DET 和 REC，但随附的 VC++ 14.50 `msvcp140.dll` 直接导入 `CreateFile2` 和 `GetSystemTimePreciseAsFileTime`。重编译后的 v6 引擎改用静态链接的 MinGW 运行库，并关闭 Vulkan。随包权重使用上游 ncnn 转换文件，权重块采用 FP16 存储，CPU 端配置 FP32 推理。模型载入成功后，进程通过本地管道接受页面。

整页 2880 检测的 Linux 探针曾被系统终止，观测到约 3.8 GiB 的子进程峰值。现采用全宽重叠分带检测，再在原渲染图上裁切文字行作识别，检测缩放仍由最长边设置决定。用户目标机的合理线程数和高分辨率页耗时需要实测。

Umi-OCR 原发行包的 CPython 3.8.10、Qt 5.15.2、PySide2 5.15.2.1 和 PyMuPDF 1.24.11 保留。软件前端 使用 Win7 的 Universal CRT。包内 `Support\Windows6.1-KB2999226-x64.msu` 取自微软面向开发者发布的离线再分发压缩包，SHA-256 为 `0e35214f66a005ceccdf400609a66a2177bb7f79f1055ceb1863aa300abcb3b3`。已具备 UCRT 的系统可直接尝试启动。是否安装备用更新需依目标机补丁状况单独决定，更新可能要求管理员权限及重启。[微软 Universal CRT 再分发下载](https://www.microsoft.com/en-us/download/details.aspx?id=48234)

## 双层 PDF 机制

默认用 PyMuPDF 在 CropBox 和显示方向下渲染临时 OCR 图像，再将识别框映射回 PDF。有效原文字行参与位置判重，图像中未索引的文字仍加入结果。写出器基于输入 PDF 添加 `Tr 3` 文字流，跳过已存在的文字，保护批注和原图数据。输出独立创建，遇到重名会报错。

包内字体由 Noto Sans CJK SC 2.004 派生。文字层采用 Unicode NFC。字体去掉与规范字符共用字形的兼容别名，使 PDF 复制和搜索可命中“年”“行”等标准编码。OCR 的标点、数字、词语由识别输出决定。样本中有全角括号被识别成半角，也有 `㐂` 未被模型识别的情况。对于加密输入，测试确认另存件保持加密。已签名 PDF 的签名效力以原件为准。[PyMuPDF PDF 文字渲染模式](https://pymupdf.readthedocs.io/en/latest/textwriter.html)

## 性能和准确率抽样

Linux 测试使用同版 ncnn 源码和实际交付模型，OpenCV 4.10.0 与 PyMuPDF 1.24.11。性能数字属于本次 Linux 环境。30 页来自同一份 10 页合成文书的三次拼接，含密集小字、低对比度页面、长行、印记、批注、已有文字层、旋转裁切和空白页。

| 项目 | 结果 |
| --- | --- |
| v6 模型载入至就绪提示 | 0.86 秒 |
| 30 页总耗时及首次页耗时 | 387.17 秒，首次页 17.33 秒 |
| 30 页平均／P50／P95 | 12.91／13.37／20.00 秒每页，含 3 个空白页 |
| 30 页采样峰值 RSS | 整体 3.19 GiB，OCR 子进程 2.64 GiB |
| 同一清晰样本，300 DPI／2880 | 2 线程 17.84 秒，4 线程 10.25 秒。各测一次，均含冷启动。 |
| 同一清晰样本，400 DPI／4320／2 线程 | 37.75 秒，整体峰值 2.88 GiB。四个搜索字段可检索。此页没有显示出准确率收益。 |

在同一组合成文书的前五页上，按 NFC 归一化、忽略空白、保留标点和字形差异，参考共 1,322 个字符。v6 编辑距离为 19，CER 1.44%，预标注关键字段 11/13 精确命中。v6 两项字段差异来自全角、半角括号。结果适用于这五页及各自管线参数。官方基准的综合识别值为 v6 medium 83.2%，中文印刷为 91.5%，来自 PaddleOCR 的多场景评测。[PaddleOCR v6 官方基准](https://www.paddleocr.ai/latest/en/version3.x/algorithm/PP-OCRv6/PP-OCRv6.html)

## 来源与实机验收入口

- Umi-OCR 原始 Rapid 发行资产的 SHA-256 与发布说明一致。[Umi-OCR v2.1.5](https://github.com/hiroi-sora/Umi-OCR/releases/tag/v2.1.5)
- medium 转换权重来自 ncnn CPU v1.2 的真实发行包。改动后的 C++ 和构建步骤在 `Licenses\Sources`。[ncnn 插件 v1.2](https://gitee.com/ginkdu/paddle-ocr-ncnn-cpp_plugin/releases/tag/v1.2)
- 由 Win7 实机从解压后的 `Umi-OCR.exe` 开始，测试中文和空格路径、离线识别、PDF 阅读器搜索复制、长批次和取消。建议先对包内合成样本完成这些操作。

## 新仓库三型号候选包验证（2026-12-08 UTC）

正式构建 [47979741911](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47979741911) 的 medium、small、tiny 三个候选包均成功组装，随包 Python 3.8.10、Qt 5.15.2、PyMuPDF 1.24.11 导入，实际中英文 CPU OCR 与 Qt 离屏 OpenGL 上下文诊断均通过。候选 ZIP SHA-256、插件与模型清单由独立 Windows Runner 核对。

独立验证 [47983091197](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47983091197) 在三个实际候选包内调用正式 `OutputPdfLayered`，均通过 300 DPI 扫描 OCR、中文精确文本提取与搜索、144 DPI 渲染像素、原内容流、页面几何、不可见文字 `3 Tr`、非嵌入 CIDFont、Identity-H、ToUnicode 和源 PDF SHA-256 不变测试。测试扫描原图未压缩时，保存过程增加 FlateDecode 无损压缩，解码流相同；另用已压缩样本对照，原始压缩图像流 SHA-256 相同。独立合成 Unicode 文字“中文㐂𠀀”成功提取和搜索，不代表 OCR 字典覆盖。三个输出 PDF 分别为 12546、12531、12543 字节。

[完整 PDF 验证证据 Artifact](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47983091197/artifacts/16133670989)。SHA-256：`59cec4a81f1adaadf506d5ad46cda742f6444a0487397e554781b29bbc062ed2`。

上述结果适用于指定样本及现代 Windows Runner，不等同于 Win7 实机 GUI、阅读器复制、全部 PDF 类型或再分发资格验收。正式 Writer 未修改。当前候选包模型来自 Avafly v0.3.1，未附带 KB2999226；前文为迁移前历史记录。
