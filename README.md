![Gemini](https://img.shields.io/badge/AI-Gemini-4285F4)
![GPT](https://img.shields.io/badge/AI-GPT-10A37F)
![DeepSeek](https://img.shields.io/badge/AI-DeepSeek-4D6BFE)

# NVIDIA macOS Driver — Smoother Edition

这是基于 NullMoth NVIDIA macOS Driver v3.4.1（`f2ca179`）的个人性能优化 fork。驱动面向 x86_64 macOS 上的 NVIDIA GeForce Turing 及更新架构。性能验证主要在 RTX 4060 Laptop、macOS 26.7.1 和 3200×2000 HiDPI 内屏上完成。上游硬件记录见 [显卡支持](docs/CARD-SUPPORT.md)。

## AI 协作开发

本项目采用人类主导、多模型协作的开发模式，借助 Google Gemini、OpenAI GPT 和 DeepSeek 进行源码分析、性能优化、技术研究及测试验证。项目维护者负责技术路线、最终决策与发布。

## 优化内容

- Metal 插件缩短 WindowServer 的资源导入与渲染提交路径，加入异步 IOSurface 上传、延迟开启动态渲染及按负载申请短时 GPU 加速；同步修复 macOS 26 Dock / 启动台 / 聚焦应用图标串图、缺 mipmap 与重启变黑问题。
- 修正 bindless 全量绑定路径遗漏的采样依赖，以及其他纹理、上传与队列同步问题。
- NVK 复用池化图像的 GPU 虚拟地址，减少重新映射，并缩短 WindowServer 提交与状态提示的竞争路径。
- NVRM 减少 KMS 空转和 RM 中断下半部的锁竞争。NVAccel 并行跟踪 DisplayPipe 完成事件并支持 10-bit `'l10r'` 零拷贝异步直翻。NVRMFB 缩小显示锁范围、改善显存池复用，并支持 opt-in 10-bit 色深与实验性 4K HDR10 输出（`nvfb10bit=1 nvfbhdr=1 nvfb30bitexp=1`）。

## 台前调度四应用切换实测

V1.1 基线是基于 NullMoth v3.1 的早期日用优化版。该版修复了 bindless 纹理同步导致的桌面马赛克，默认启用 WindowServer 快速路径、NVK 虚拟地址复用和 NVRM 只读页固定回退（`debug.nvrm_upin_ro=1`）。

- **165 Hz 平均帧率测试**。V1.1 为 **81.4–81.9 FPS**，WindowServer 安全模式为 **46.7 FPS**。V1.6 开启内核优化后平均为 **86.77 FPS**（`p95 22.89 ms`）；同步至上游 **v3.4.1** 后三轮平均 **84.86 FPS**（峰值轮 **94.17 FPS**，**p95 19.16 ms / p99 25.19 ms**）；**v3.4.1-r2（10-bit `'l10r'` 零拷贝直翻）**三轮平均 **85.97 FPS**（**p50 11.96 ms / p95 19.13 ms**，100% 零拷贝命中）。
- **60 Hz Low 帧测试**。V1.1 的 **1% Low 为 15.72 FPS，5% Low 为 23.03 FPS**。V1.6 三轮平均 **1% Low 为 25.54 FPS，5% Low 为 28.31 FPS**（满帧率 `87.6%`）；**v3.4.1** 三轮平均 **53.06 FPS**，**1% Low 为 24.80 FPS（首轮 29.43 FPS），5% Low 为 28.57 FPS**，满帧率 **92.4%**；**v3.4.1-r2（10-bit）**三轮平均 **52.36 FPS**（**p50 16.99 ms / p95 33.17 ms**，100% 零拷贝命中）。

测试条件与各轮数据见 [性能记录](docs/PERFORMANCE.md)。

## 下载与手动安装

| tar.gz | 适用场景 | 验证状态 |
|---|---|---|
| `smoother-edition-3.4.1-r2.tar.gz` | 已经能正常启动并加载 Metal 的 NullMoth / Smoother v3.4.1 环境，手动更新优化组件 | macOS 26.7.1 真机安装、165/60 Hz 10-bit 实测、图标验收和回退通过 |
| `smoother-edition-3.4.1-r2-full.tar.gz`（完整包） | 全新安装，解压后使用包内 `install.sh` 与 `uninstall.sh` | 静态与签名校验通过；未做清洁安装或卸载实测 |

增量包只替换优化过的驱动组件；完整包以上游 NullMoth v3.4.1 完整发行包为底，保留音频、SMN/HDA/GPU kext、NMTrustList 模板、Vulkan loader、DLSS/boost 工具和视频编解码库等全部随包组件。两版均提供 macOS 15 和 26 各自的 NVAccel。完整包须先用 1401 配置 EFI 并确认 OpenCore 启动菜单里的恢复入口，再进行清洁安装。安装时会获取 NVIDIA 固件。参阅 [增量包安装与恢复](docs/MANUAL-INSTALL.md) 和 [完整包安装与卸载](docs/FULL-INSTALL.md)。

## 文档

- [变更记录](CHANGELOG.md)
- [驱动架构](docs/HOW-IT-WORKS.md)
- [故障排查](docs/TROUBLESHOOTING.md)
- [从源码构建](DEVELOPING.md)
- [组件来源和许可证](docs/PROVENANCE.md)

## 来源与致谢

驱动基线来自 [NullMoth](https://github.com/nullmoth/nvidia-macos-driver)。移植包含 [omarallsharkawy 的 LOQ 优化](https://github.com/omarallsharkawy/loq-perf/tree/c4abc33) 和 januory 的 3.1 改动。各组件的许可证及署名见 [LICENSE](LICENSE)、[NOTICE](NOTICE) 和 [licenses](licenses/)。
