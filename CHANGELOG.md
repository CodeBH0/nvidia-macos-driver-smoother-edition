# 变更记录

## Smoother Edition · v3.4.1-r2

- **10-bit 色深与实验性 HDR10（opt-in）**：移植上游 PR #797 与 PR #799（Patch 2），在 `NVRMFB.kext` 与 `NVAccel.kext` 中新增 10-bit `'l10r'` 零拷贝异步直翻与 DisplayPort HDR10 协商，使用内核安全 64-bit 整型双像素转换（0 条 `xmm`/`ymm` 指令），通过启动参数 `nvfb10bit=1 nvfbhdr=1 nvfb30bitexp=1` 按需开启。
- **macOS 26 Dock / 启动台 / 聚焦图标修复**：
  - 合入上游 PR #757（`plugin/NVMTLObjects.m`）：render-target barrier 结束并恢复当前 Vulkan render pass，并在 Smoother 动态渲染路径强制走 `fullBarrier:YES`，修复 `App Store / Freeform / Photo Booth / Chess / Messages / Notes / Photos` 图标串图与条纹。
  - 合入上游 PR #756（`plugin/NVMTLObjects.m`）：`newTiledTextureWithDescriptor:` 拷贝退路补全半浮点与 10-bit mipmap，修复聚焦搜索缩小图标空白。
  - 合入 GeekAudio `5b75cd73fa`（`plugin/NVMTLEmbedded.m`）：embedded argument buffer 写入直连 IOSurface storage texture 时标记 `nvmtl_surf_dirty`，修复重启后启动台/Dock 图标变黑。
- **已知保留项**：外接 HDR10 画面已确认点亮，但“照片”未加载完成显绿与快速切 HDR 照片卡死、以及 `Reminders.app` 图标三圆点残余条纹暂不在此版处理。

## Smoother Edition · v3.4.1

- 同步上游 NullMoth v3.2–v3.4.1（`f2ca179`）的安全加固与稳定性修复：16 KiB escape 缓冲上限与短读检查、用户页 pin 配额统计、表面共享权限与客户端归属校验、Metal 翻译器/日志串行化加固、AGDC 锁统一与 `NMTrustList` 代码签名白名单支持。
- 保留全部 Smoother Edition V1.6 性能优化，并将上游 `nvk-boost-apps` 策略合入 `nvk-perf-boost-burst`。
- 在 `NVRM.cpp` 补齐同进程无锁 `gProcRoots` 归属表，解决独立表面共享连接 `surfVramFd` 被单连接归属校验拦截导致的零拷贝翻页退化问题，同时保持跨进程隔离。
- 将 `NVRMFB` 的 `debug.nvrmfb_flip_latch_auto` 默认值设为 `0`，避免 165 Hz 面板自动切入延迟翻页模式引发帧回退（需 143+ Hz 延迟模式时仍可手动开启）。
- `uninstall.sh` 完整包分支补齐 `NMTrustList` 移除；发行物以官方 v3.4.1 完整包为底组装增量包与完整包。

## Smoother Edition · V1.6

- 纳入 LOQ 与 januory 的 3.1 改动，同步 NVRM、NVMTL、AIR 翻译器和视频组件的构建与实现。
- 修复 bindless 采样纹理、上传和队列提交的同步问题，恢复桌面模糊与透明效果。
- 为 WindowServer 启用快速资源导入、池化地址复用、非阻塞负载提示、异步上传和延迟开启渲染。
- 优化 KMS 定时器和中断下半部、NVAccel 显示队列以及 NVRMFB 显存分配与翻页等待。
- 发行物为 `tar.gz`，分为已完成真机安装与回退的增量包，以及暂未经过实机安装或卸载测试的完整实验包。

## 上游 v3.1 基线

上游 NVK 基于 Mesa 26.3 的固定提交，包含 NAK 晚期内存访问拆分、命令流映射调整与既有硬件兼容修复。其它版本的完整变更记录保存在 fork 的上游提交历史中（`git show 45040e97:CHANGELOG.md`）。
