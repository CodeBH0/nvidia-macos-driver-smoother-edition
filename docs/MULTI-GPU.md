# 多显卡机器的选卡

> 多显卡环境下的选卡，此版本未做测试。

先用 `system_profiler SPDisplaysDataType` 确认 macOS 枚举到的 GPU 与当前显示连接。对同型号的多张卡，按 PCI 位置识别设备。若 GPU 与显示分属不同设备，还要检查 Metal 设备选择和显示合成目标。

V1.6 的性能数据来自单张 RTX 4060 Laptop。多卡工作负载的实现与限制参阅 [多卡设计](MULTI-GPU-DESIGN.md) 和 [主 GPU 选择实验](AUTO-PRIMARY-GPU.md)。
