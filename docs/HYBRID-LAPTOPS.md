# 混合显卡笔记本

> Intel 核显与 NVIDIA 的混合显卡路径，此版本未做测试。
> AMD 核显与 NVIDIA 的混合显卡路径，此版本不做测试。

先从固件或其它操作系统确认内屏与外接口分别连到哪块 GPU。直连 NVIDIA 的屏幕由 NVRMFB 管理。接到 Intel 或 AMD iGPU 的屏幕需要独立的显示路径，NVIDIA 负责渲染时还要把合成结果传给实际扫描输出的 GPU。

上游实验组件包括 `NMIntelFB`、`NMGopFB` 及 `nmhybridresume=1` 对应的恢复路径。切换固件 MUX 后要重新确认拓扑。内屏、外接屏、亮度、睡眠及 Type-C 热插拔各自验证。Smoother Edition 的性能基线使用 NVIDIA 直连内屏。
