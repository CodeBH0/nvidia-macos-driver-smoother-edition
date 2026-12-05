# 显卡支持与验证

> RTX 4060 Laptop 以外的显卡兼容性，此版本未做测试。

上游 v3.1 面向 Turing 及更新架构，包括 GTX 16、RTX 20/30/40/50、TITAN RTX、部分 Quadro RTX 和 T 系列。上游支持表含 251 个显示设备 PCI ID，源码可在 `package/install.sh` 的 `SUPPORTED_IDS` 中查看。设备 ID 在表内表示启动路径识别该卡，具体显示和应用功能取决于芯片与接线。

本 fork 的桌面性能记录来自 RTX 4060 Laptop（AD107）。上游主要以 RTX 5060 验证日常功能。Pascal、Maxwell 与更早架构另有上游实验线路。对于笔记本，请同时确认 [混合显卡拓扑](HYBRID-LAPTOPS.md)。
