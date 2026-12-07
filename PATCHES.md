# PATCHES

## 迁移提交映射

按原项目四个提交的顺序重建；第二个节点起仅维护 PP-OCRv6 medium CPU。原仓库未修改，旧发行附件未迁移。

| 原始 Commit | 本仓库 Commit | 内容 |
| --- | --- | --- |
| `e294d2936961733893f957099ad46e7ef246a6ac` | `c3f0fd3731e81ec8ce3a27df24a1e10440f61cb9` | 许可证 |
| `c85f7a7179140b06b33a0003c0b6c40409fde3e7` | `d7c7c9616702a513f027a644be6a9f2548da8894` | Win7 x64 离线源码 |
| `9d84b0f1e69064bab1a80970c2f247df9fd229c3` | `b800aa04637e8492a7a3b138c2e6bbb0d4909860` | 修复 Windows PDF 文件句柄冲突 |
| `89913ca990cf26477714283e595a5aeb82b7a2d1` | 包含本文件的首次提交（正式 PATCH） | 非嵌入式文字层及无损保存 |

第四个提交的哈希取决于本文件内容，不能直接写入自身；克隆仓库后使用 `git log --diff-filter=A --format=%H -- PATCHES.md` 获取该提交的完整 SHA。

## 正式 Layered PDF 补丁

- 非嵌入式 CIDFont、Identity-H、自定义 ToUnicode，保留 Unicode 补充平面字符。
- 新增 OCR 文字层不嵌入完整 OTF/TTF；随包字体仅用于度量，不删除原 PDF 自带字体。
- 不可见文字采用 render mode 3。
- 保留 Windows 文件句柄修复，另存独立文件。
- 使用 garbage=4、无损流压缩、deflate_images=False，不主动重编码图像。
- 2026-12-03：用户报告已部署 Win7 环境实际测试通过；保留此实现作为正式基线，不重复既有验收。不同 PDF 阅读器覆盖和迁移后新整包未独立验证。

## 发行状态

当前迁移仅包含源码、文档、构建脚本和许可证。新离线 ZIP 未生成，未发布 Release。历史性能和验证数据只对应迁移前相应版本。
