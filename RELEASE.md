# NVIDIA macOS Driver — Smoother Edition v3.4.1-r2

基于 NullMoth NVIDIA macOS Driver v3.4.1（`f2ca179`）的个人性能优化版。本版本在保留 v3.4.1 全部 WindowServer 桌面合成与台前调度切换优化的基础上，新增 **10-bit 零拷贝直翻与实验性 4K HDR10 输出**，并合入 **macOS 26 Dock / 启动台 / 聚焦应用图标修复**。

## 主要改动

- **10-bit 色深与实验性 HDR10 输出（opt-in）**：移植上游 PR #797 与 PR #799（Patch 2），支持 10-bit `'l10r'`（ARGB2101010）零拷贝异步直翻与 DisplayPort HDR10 协商；内核像素转换采用安全 64-bit 整型双像素实现（零 `xmm`/`ymm` 指令），默认关闭，通过启动参数按需启用（`nvfb10bit=1 nvfbhdr=1 nvfb30bitexp=1`）。
- **macOS 26 应用图标修复**：
  - 合入上游 PR #757（[plugin/NVMTLObjects.m](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/main/plugin/NVMTLObjects.m)）：RenderBox 对当前渲染目标调用 barrier 时结束并恢复 Vulkan render pass（走无条件完整屏障 `fullBarrier:YES`），消除 `App Store / Freeform / Photo Booth / Chess / Messages / Notes / Photos` 等系统图标的互相串图与彩色条纹。
  - 合入上游 PR #756：`newTiledTextureWithDescriptor:` 拷贝退路自动生成半浮点（`RGBA16Float`）与 10-bit mipmap，修复聚焦搜索与缩小视图下图标不可见的问题。
  - 合入 GeekAudio `5b75cd73fa`（[plugin/NVMTLEmbedded.m](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/main/plugin/NVMTLEmbedded.m)）：embedded argument buffer 写入直连 IOSurface 的 storage texture 时同步标脏发布至 CPU 内存，修复重启后启动台/Dock 图标变黑。
- **继承 v3.4.1 全部桌面流畅度与安全加固**：完整保留 bindless 同步修复、WindowServer 异步上传/延迟渲染/自适应 boost、NVK 池化 VA 复用、`gProcRoots` 同进程零拷贝表面归属、165 Hz 同步 flip latch 及上游 v3.2–v3.4.1 全部安全加固。

## 已知限制

- **HDR 照片应用兼容**：外接 HDR10 显示器下已确认可点亮 HDR10 画面，但“照片”应用中未加载完成的照片可能显示绿色、快速左右切换 HDR 照片仍可能引发卡死（内屏 10-bit SDR 不受影响）；本次暂不修复。
- **提醒事项（Reminders）图标**：三个彩色圆点上仍可能出现残余条纹，其余已测系统应用图标（`App Store / Freeform / Photo Booth / Chess / Messages / Notes / Photos`）均正常。

## 下载与手动安装

| tar.gz | 适用场景 | 验证状态 |
|---|---|---|
| `smoother-edition-3.4.1-r2.tar.gz` | 已有可正常启动并加载 Metal 的 NullMoth / Smoother v3.4.1 环境，手动更新优化组件 | macOS 26.7.1 真机安装、165/60 Hz 10-bit 实测、图标验收和回退通过 |
| `smoother-edition-3.4.1-r2-full.tar.gz`（完整包） | 全新安装，解压后使用包内 `install.sh` 与 `uninstall.sh` | 静态、SHA256SUMS、签名与运行时探针校验通过；未做清洁安装或卸载实测 |

增量包仅替换优化过的驱动组件（更新后请清空系统与用户图标缓存并重启 `Dock`）；完整包以上游 NullMoth v3.4.1 完整发行包为底，保留音频、SMN/HDA/GPU kext、NMTrustList 模板、Vulkan loader、DLSS/boost 工具和视频编解码库等全部随包组件。两版均提供 macOS 15 和 26 各自的 `NVAccel.kext`。如需开启 10-bit / HDR10，在 OpenCore `boot-args` 中加入 `nvfb10bit=1 nvfbhdr=1 nvfb30bitexp=1`。参阅 [增量包安装与恢复](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/main/docs/MANUAL-INSTALL.md) 和 [完整包安装与卸载](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/main/docs/FULL-INSTALL.md)。

## 实测范围

- 硬件环境：RTX 4060 Laptop（AD107）、macOS 26.7.1（25G241）、3200×2000 HiDPI 直连内屏（`30-Bit Color (ARGB2101010)`、`NVRMLastModeLinkBpc=10`、`NVRMExpDesktopDepth=1`、`NVRMExpScan30=1`）；外接雷鸟 R27U81 确认 HDR10 点亮。
- **165 Hz 10-bit 四应用台前调度切换（3 轮，1226 间隔）**：均值 **85.97 FPS**（vs 8-bit 84.86），`1% Low 24.25 FPS`（R2 33.06），`p50 11.96 ms`，`p95 19.13 ms`，`p99 30.83 ms`；`'l10r'` 零拷贝异步直翻 **2873/2873（100%）**，0 拷贝退路、0 超时、0 帧回退。[性能记录](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/main/docs/PERFORMANCE.md)。
- **60 Hz 10-bit 四应用台前调度切换（3 轮，742 间隔）**：均值 **52.36 FPS**（vs 8-bit 53.06），`1% Low 19.93 FPS`（R3 25.33），`p50 16.99 ms`，`p95 33.17 ms`，`p99 35.00 ms`，满帧率（1-vb）**87.1%**；`'l10r'` 零拷贝异步直翻 **1679/1679（100%）**，0 异常。
- **图标回归测试**：`test_target_barrier.py`（11/11）、`test_tiled_copy_mips.py`（7/7）与 RTX 4060 实机 `test_embedded_iosurface_publication.m`（0/4096 误差）全部通过；7/8 问题系统图标实机对比 0 像素偏差。
- macOS 15、其他显卡型号未做本轮真机测试；AMD 显卡及 AMD 核显相关路径不做测试。

## 致谢

感谢 NullMoth 提供驱动基线，感谢 eoncn（PR #797）、Brucelaw0327（PR #799）、Lamaaar（PR #756 / #757）、GeekAudio（`5b75cd73fa`）、omarallsharkawy（LOQ 优化）及 januory 的贡献。各组件的来源、署名和许可证见 [组件来源和许可证](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/main/docs/PROVENANCE.md)。
