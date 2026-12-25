# 桌面性能与运行开关

硬件为 RTX 4060 Laptop（AD107），macOS 26.7.1，3200×2000 内屏（逻辑 1600×1000）。使用 `debug.nvrmfb_flip_latch=1`，工作负载为台前调度四应用切换。

V1.1 基线是基于 NullMoth v3.1 的早期日用优化版。该版修复了 bindless 纹理同步导致的桌面马赛克，默认启用 WindowServer 快速路径、NVK 虚拟地址复用和 NVRM 只读页固定回退（`debug.nvrm_upin_ro=1`）。

## 165 Hz 台前调度切换

| 配置 | 刷新率 | 平均帧率 | p95 帧时间 |
|---|---:|---:|---:|
| WindowServer 安全模式 | 165 Hz | 46.7 FPS | — |
| V1.1 | 165 Hz | 81.4–81.9 FPS | 25.0–25.8 ms |
| V1.6，内核优化关闭 | 165 Hz | 84.69 FPS | 23.89 ms |
| V1.6，内核优化开启 | 165 Hz | 86.77 FPS | 22.89 ms |
| **v3.4.1（3 轮，1 kHz 去混叠）** | **165 Hz** | **84.86 FPS**（峰值轮 94.17） | **19.16 ms**（p99 25.19 ms） |
| **v3.4.1-r2（10-bit `'l10r'`，3 轮）** | **165 Hz** | **85.97 FPS**（1% Low 24.25） | **19.13 ms**（p50 11.96 / p99 30.83 ms） |
## 60 Hz Low 帧测试

四应用台前调度切换时，以 1 kHz 轮询翻页计数器。1% Low 和 5% Low 分别取最慢 1% 和 5% 帧间隔的平均值，再换算为 FPS。

| 配置 | 平均帧率 | 1% Low | 5% Low | p95 帧时间 | 帧间隔 > 41.67 ms |
|---|---:|---:|---:|---:|---:|
| V1.1 基线 | 52.57 FPS | 15.72 FPS | 23.03 FPS | 33.83 ms | 2.1% |
| V1.5，NVK 提交隔离 | 57.29 FPS | 24.99 FPS | 31.12 FPS | 22.85 ms | 0.5% |
| V1.6，后台媒体转换与持续 GPU 负载 | 52.85 FPS | 25.54 FPS | 28.31 FPS | 33.38 ms | 0.4% |
| **v3.4.1（3 轮，1 kHz 去混叠）** | **53.06 FPS** | **24.80 FPS**（首轮 29.43） | **28.57 FPS** | **33.13 ms**（p99 34.28 ms） | **0.3%**（首轮 0.0%） |
| **v3.4.1-r2（10-bit `'l10r'`，3 轮）** | **52.36 FPS** | **19.93 FPS**（R3 25.33） | — | **33.17 ms**（p50 16.99 / p99 35.00 ms） | 1-vb 87.1% |

v3.4.1-r2 开启 `nvfb10bit=1 nvfbhdr=1 nvfb30bitexp=1` 后，165 Hz（2873/2873）与 60 Hz（1679/1679）均保持 **100% `'l10r'` 零拷贝异步直翻**，0 拷贝退路、0 超时、0 帧回退。v3.4.1 60 Hz 三轮共记录 752 个帧间隔，1-vb 满帧率达 **92.4%**（V1.6 为 87.6%），期间零拷贝翻页 100% 命中，0 超时。V1.6 三轮共记录 749 个帧间隔，各版本的后台负载不同，表中的结果用于记录各次测试条件下的表现。

V1.1 已验证 60、120、165 Hz 可正常切换。

## 运行时排查

创建 `/private/var/run/nvmtl-ws-safe` 可关闭 WindowServer 的默认快速路径，删除该文件可重新启用。可以用 `nvmtl-no-asyncup`、`nvmtl-no-lazypass` 和 `nvmtl-no-boost` 单项排查，同目录下的 `nvk-no-reuse-va` 用于关闭地址复用。NVK 的延迟平铺渲染只用于满足条件的 CLEAR pass，可用同目录的 `nvk-no-late-tiled-color` 关闭。开关由驱动定时检查，持续对比时使用相同的窗口布局。

```sh
sysctl debug.nvrm_upin_ro debug.nvrmfb_flip_latch debug.nvrmfb_flip_latch_auto debug.nvrmfb_flip_latch_timeouts
sysctl debug.nvrm_kms_nonstall_skipped debug.nvrmfb_vram_pool_hits debug.nvaccel_iop_flips debug.nvaccel_iop_flip_unwritten
sysctl debug.nvaccel_iop_flip_l10r debug.nvaccel_iop_copy_l10r
```
