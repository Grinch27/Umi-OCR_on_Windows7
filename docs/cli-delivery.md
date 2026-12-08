# Win7 x64 PP-OCRv6 CLI 工程交付

当前候选版本基于 Umi-OCR 2.1.5、PP-OCRv6、纯 CPU、离线运行。GUI RC1 草稿与 CLI 工程候选独立管理。本文不构成公开发行授权或许可证合规结论。

## 下载与来源

精简 CLI 构建提交：`7d077b007bd9c89d61f59a5b4a0ae096b4c6d3a3`。

[Run 48088802041](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48088802041)，三个矩阵 Job 均 success。

| 型号 | 下载 Artifact | Job | 内部 ZIP bytes | 内部 ZIP SHA-256 |
| --- | --- | --- | ---: | --- |
| medium | [16178364699](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48088802041/artifacts/16178364699) | 147556477638 | 99263964 | `82113292695241803a270a251421dd87d6a2bcd9e669dda842d43dc07870bc0a` |
| small | [16178334557](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48088802041/artifacts/16178334557) | 147556477189 | 68666425 | `894d5b2fa157a22ac9ad53fabfdd4968963604a2e558d71741e7fbbbbdfa9c8f` |
| tiny | [16181110432](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48088802041/artifacts/16181110432) | 147556476688 | 59154988 | `08743fbc3cf5b4e74149bc92521b15ed75d416b24a9b8f7d5bb78d0988b9ce6f` |

内部文件名为 `Umi-OCR-Win7-x64-CLI-PP-OCRv6-{medium|small|tiny}-CPU-Offline-candidate.zip`。解开 Actions 下载的外层 ZIP 后，再解压内部运行 ZIP。表中散列仅适用于内部 ZIP。截至 2026-12-08，三个 Artifact 未过期，API 返回到期时间 2027-03-08T15:03:20Z；请及时留存。

原始二进制提交 `a4c06ba0b695359f355d9c35fd8469ce77646c9c`，[Build Run 47984445823](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823)，[运行时来源 Artifact 16134013038](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16134013038)，[对应源码候选 Artifact 16133903235](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16133903235)。CLI 新增代码及组包规则以 CLI 构建提交为准。原始源码候选不是包含新 CLI 代码的最终对应源码交付。

初始 CLI 回退基线：[Run 48087244651](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48087244651)，medium 16178998746、small 16180790563、tiny 16179169305。

GUI RC1：Tag `v2.1.5-win7-ppocrv6-rc1`，Release ID 473868171，Draft=true、Pre-release=true；[草稿](https://github.com/Grinch27/Umi-OCR_on_Windows7/releases/tag/untagged-2f9948a761274608445b)。GUI 资产 ID 分别为 850850857、850850858、850850850。本 CLI 不包含 GUI 启动器，不修改 GUI 草稿。

## 使用方法

目标 Windows 7 SP1 x64，CPU 支持 AVX2/F16C/FMA 和 OS AVX 状态支持；系统需要兼容 DLL 加载 API（KB2533623 或等效更新）和 UCRT（KB2999226 或等效更新）。不自动安装系统更新。解压到用户可写目录（OCR 配置文件在插件目录临时创建），各型号单独解压，不混用模型目录。无需安装额外 Python。

在 CMD 中调用解压目录的 Umi-OCR-CLI.cmd。以下示例以 tiny 解压后的目录重命名为 C:\UmiOCR\tiny 为例：

```bat
"C:\UmiOCR\tiny\Umi-OCR-CLI.cmd" --help
"C:\UmiOCR\tiny\Umi-OCR-CLI.cmd" "image.png"
"C:\UmiOCR\tiny\Umi-OCR-CLI.cmd" "image.png" "scan.pdf" --output-dir "output"
"C:\UmiOCR\tiny\Umi-OCR-CLI.cmd" "scan.pdf" --dpi 400 --threads 4
```

默认 300 DPI、2 线程；DPI 可选 300/400，线程可选 1/2/4。图片结果以 UTF-8 JSON Lines 写入 stdout，code 100 表示有文本，101 表示无文本。PDF 生成 <原文件名不含扩展名>.layered.pdf，默认在源文件目录；--output-dir 指定 PDF 输出目录，相对路径基于调用者工作目录。图片 JSON 不写入该目录。多文件顺序处理，遇到错误停止，先前已成功生成的文件保留；同名输出不覆盖。退出码：0 成功（含无文本），1 运行失败，2 argparse 参数错误。错误输出 stderr。当前无 --version；型号以独立包文件名及模型目录为准。当前 CLI 不支持加密 PDF；页面渲染上限 4800 万像素。无需联网，不启动 GUI。

## 实际验收及边界

- Run 48088802041：三型号现代 Windows 2025 Runner 上实际通过 CMD、Unicode/空格输入路径、图片 OCR、300 DPI Layered PDF、空白页、页面几何、像素、内容流、源文件保留和防覆盖。每型号裁减 1122 个 GUI 文件、65122221 bytes 未压缩内容；保留 23 个 CRT 实例及受保护通知文件。
- [Run 48089400189](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48089400189)，Job 147558579365，[证据 16180513902](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48089400189/artifacts/16180513902)：tiny 旋转页、非零 CropBox、混合页、纯原生文字页通过。
- [Run 48090036524](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48090036524)，Job 147560857712，[证据 16181790671](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48090036524/artifacts/16181790671)：tiny 中文/空格安装目录、独立调用者目录、相对路径、多文件输入和退出码 0/1/2 实测通过。剩余 py_src 82 文件、压缩成员合计 177534 bytes，PySide2/shiboken2 包含需保留的 CRT 和通知，暂不继续裁减。

## 真实 Win7 验收入口

在真实 Win7 SP1 x64 断网环境，分别测试三个独立包。用 --help 确认 Python 启动，复制随包 Test\Sample.pdf 至测试目录，执行默认参数 PDF OCR；检查退出码 0、输出 PDF 可搜索及复制“中华人民共和国”、页面外观和原文件不变。另用图片测试 OCR JSON、含中文/空格的安装和输入路径，测试已有输出不被覆盖。记录型号、内部 ZIP SHA-256、CPU、系统更新、实际命令、退出码和错误日志。GUI RC1 应单独进行 GUI 实机验证。现代 Runner 结果不能代替实际 Win7 验收。

## 发行约束

真实 Win7 验收、适用 CRT 再分发资格、模型来源与许可、对应源码及最终通知仍待确认。见 [distribution.md](distribution.md)。当前三个 CLI 是工程候选，不创建新 Release，不公开发布。GUI 草稿保持原样。没有实际缺陷或新增授权时停止工程执行；不为文档变更重新构建。
