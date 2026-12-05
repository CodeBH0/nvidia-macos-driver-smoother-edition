# 驱动架构

```text
应用 / WindowServer
  → NVMTLDriver.bundle → AIR 翻译器 → SPIR-V
  → NVK（Mesa Vulkan + NAK）→ NVRM → GPU
```

`kexts/NVRM` 将 NVIDIA 的开放内核模块接到 XNU，管理资源、地址空间和 GPU 中断。`NVAccel` 提供 macOS 图形加速与 WindowServer 合成接口。`NVRMFB` 管理显示模式、扫描输出、显存与翻页。`NVRMAGDC` 连接 Apple 图形显示策略。

`plugin/` 实现 Metal 驱动并调度 Vulkan 工作。`translator/` 将 AIR 着色器翻译为 SPIR-V。`nvk/` 保存针对 Mesa 固定基线的补丁，编译后的 NVK 驱动由 Metal 插件加载。NVIDIA GSP 固件使用与 RM 对应的 620.70.06 版。

用户态优化主要在 WindowServer 内生效。`nvmtl_hazard.h` 跟踪各绑定路径的读写，在采样之前补齐资源屏障。安全模式和关闭单项优化的方法见 [性能记录](PERFORMANCE.md)。
