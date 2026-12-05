# 自动选择主 GPU 的实验

> 自动选卡，此版本未做测试。

`kexts/NVPrimarySelector` 和 `build/build_primary_selector.sh` 属于上游实验路径。它按启动时看到的 GPU 与显示关系选择主设备，适用于多卡的诊断与验证。测试时记录 PCI 路径、连接器、启动显示和 Metal 枚举结果，并与手动选卡结果核对。

手动更新包针对基础驱动组件。多卡配置参阅 [多显卡机器的选卡](MULTI-GPU.md)。
