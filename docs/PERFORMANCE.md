# 桌面性能与运行开关

硬件为 RTX 4060 Laptop（AD107），macOS 26.7.1，3200×2000 内屏（逻辑 1600×1000）。使用 `debug.nvrmfb_flip_latch=1`，工作负载为台前调度四应用切换。

| 配置 | 刷新率 | 平均帧率 | p95 帧时间 |
|---|---:|---:|---:|
| WindowServer 安全模式 | 165 Hz | 46.7 FPS | — |
| V1.1 | 165 Hz | 81.4–81.9 FPS | 25.0–25.8 ms |
| V1.6，内核优化关闭 | 165 Hz | 84.69 FPS | 23.89 ms |
| V1.6，内核优化开启 | 165 Hz | 86.77 FPS | 22.89 ms |
| V1.5，NVK 提交隔离 | 60 Hz | 57.29 FPS | 22.85 ms |
| V1.6，后台媒体转换与 GPU 负载同时运行 | 60 Hz | 52.85 FPS | 33.38 ms |

60 Hz 使用 1 kHz 轮询翻页计数器，V1.6 三轮共记录 749 个帧间隔，1% Low 为 25.54 FPS。V1.1 已验证 60、120、165 Hz 可正常切换。两组 60 Hz 记录的后台负载不同，帧率差值同时包含负载差异。

## 运行时排查

创建 `/private/var/run/nvmtl-ws-safe` 可关闭 WindowServer 的默认快速路径，删除该文件可重新启用。可以用 `nvmtl-no-asyncup`、`nvmtl-no-lazypass` 和 `nvmtl-no-boost` 单项排查，同目录下的 `nvk-no-reuse-va` 用于关闭地址复用。NVK 的延迟平铺渲染只用于满足条件的 CLEAR pass，可用同目录的 `nvk-no-late-tiled-color` 关闭。开关由驱动定时检查，持续对比时使用相同的窗口布局。

```sh
sysctl debug.nvrm_upin_ro debug.nvrmfb_flip_latch debug.nvrmfb_flip_latch_timeouts
sysctl debug.nvrm_kms_nonstall_skipped debug.nvrmfb_vram_pool_hits
```
