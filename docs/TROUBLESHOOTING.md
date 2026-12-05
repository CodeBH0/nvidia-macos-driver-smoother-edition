# 故障排查

## 启动后没有加速

检查 `kmutil showloaded --list-only` 中的 NVRM、NVRMFB、NVRMAGDC 和 NVAccel，再用 `system_profiler SPDisplaysDataType` 确认显卡与 Metal。确认 macOS 已批准驱动、AuxKC 包含对应 kext，以及实际启动的 OpenCore 带有原先可用的配置。

```sh
sysctl kern.bootargs
kmutil showloaded --list-only | grep -i nullmoth
system_profiler SPDisplaysDataType
log show --last boot --predicate 'process == "kernelmanagerd" OR process == "WindowServer"'
```

## 黑屏、马赛克或窗口切换卡顿

能登录时先试 [WindowServer 安全模式](PERFORMANCE.md#运行时排查)。核对插件、NVK、NVRMFB 与 NVAccel 是否来自同一套构建，并确认驱动目录可供 WindowServer 读取。若无法登录，用 OpenCore 的 `-nvoff` 启动后按 [恢复说明](MANUAL-INSTALL.md#恢复) 还原。

混合显卡笔记本要确认内屏实际接在哪块 GPU。多卡系统可参阅 [多卡选择](MULTI-GPU.md)，睡眠后出现故障可参阅 [睡眠与唤醒](SLEEP-WAKE.md)。
