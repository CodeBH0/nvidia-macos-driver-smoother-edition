# NVIDIA macOS Driver — Smoother Edition v3.4.1

基于 NullMoth NVIDIA macOS Driver v3.4.1（`f2ca179`）的个人性能优化版，在同步上游 v3.2–v3.4.1 安全加固与稳定性修复的基础上，保留全部 WindowServer 桌面合成与台前调度切换优化。

## 主要改动

- 同步上游 v3.2–v3.4.1 的内核与用户态安全加固（escape 缓冲上限、用户页 pin 配额、表面共享归属校验、`NMTrustList` 支持、日志与翻译器串行化）。
- 修复 `surfVramFd` 与上游单连接归属校验冲突的问题（改用同进程无锁归属表，保持跨进程隔离），恢复 100% 零拷贝翻页。
- 默认关闭高刷自动延迟翻页（`debug.nvrmfb_flip_latch_auto=0`），保持 165 Hz 同步 flip latch，消除帧回退。
- 保留 V1.6 全部优化：bindless 同步修复、WindowServer 异步上传/延迟渲染/自适应 boost、NVK VA 复用与连接隔离、KMS 空转抑制与显存池复用。

## 下载与手动安装

| tar.gz | 适用场景 | 验证状态 |
|---|---|---|
| `smoother-edition-3.4.1.tar.gz` | 已经能正常启动并加载 Metal 的 NullMoth v3.4.1 环境，手动更新优化组件 | macOS 26.7.1 真机安装、165/60 Hz 实测和回退通过 |
| `smoother-edition-3.4.1-full.tar.gz`（完整包） | 全新安装，解压后使用包内 `install.sh` 与 `uninstall.sh` | 静态与签名校验通过；未做清洁安装或卸载实测 |

增量包只替换优化过的驱动组件；完整包以上游 NullMoth v3.4.1 完整发行包为底，保留音频、SMN/HDA/GPU kext、NMTrustList 模板、Vulkan loader、DLSS/boost 工具和视频编解码库等全部随包组件。两版均提供 macOS 15 和 26 各自的 NVAccel。完整包须先用 1401 配置 EFI 并确认 OpenCore 启动菜单里的恢复入口，再进行清洁安装。安装时会获取 NVIDIA 固件。参阅 [增量包安装与恢复](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/main/docs/MANUAL-INSTALL.md) 和 [完整包安装与卸载](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/main/docs/FULL-INSTALL.md)。

## 实测范围

- 在 RTX 4060 Laptop（AD107）、macOS 26.7.1（25G241）和 3200×2000 HiDPI 直连内屏上完成手动装机、165 Hz / 60 Hz 实测及基线快照验证（重建 `NMTrustList.kext` 与 `AuxiliaryKernelExtensions.kc`）。
- **165 Hz 四应用台前调度切换（3 轮，1 kHz 去混叠）**：均值 **84.86 FPS**（峰值轮 **94.17 FPS**），`1% Low 32.25 FPS`，`p50 11.73 ms`，`p95 19.16 ms`，`p99 25.19 ms`，`max 42.45 ms`；期间零拷贝翻页 100% 命中，0 超时、0 帧回退。[性能记录](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/main/docs/PERFORMANCE.md)。
- **60 Hz 四应用台前调度切换（3 轮，1 kHz 去混叠）**：均值 **53.06 FPS**，`1% Low 24.80 FPS`（首轮 **29.43 FPS**），`5% Low 28.57 FPS`，满帧率（1-vb）**92.4%**，`p99 34.28 ms`，`3+vb` 仅 **0.3%**（首轮 **0.0%**）。
- macOS 15、其他显卡型号和外接显示器，此版本未做真机测试。AMD 显卡及 AMD 核显相关路径，此版本不做测试。

## 致谢

感谢 NullMoth 提供驱动基线，感谢 omarallsharkawy 的 LOQ 优化及 januory 的改动。各组件的来源、署名和许可证见 [组件来源和许可证](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/main/docs/PROVENANCE.md)。
