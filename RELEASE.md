# NVIDIA macOS Driver — Smoother Edition V1.6

基于 NullMoth NVIDIA macOS Driver v3.1（`45040e97`）的个人性能优化版，主要改善 WindowServer 的桌面合成和台前调度切换。

## 主要改动

- 修复 bindless 全量绑定路径遗漏的采样依赖，以及纹理上传和队列提交中的同步问题。
- 缩短 WindowServer 的资源导入和提交路径，加入 IOSurface 异步上传、延迟开启渲染及按负载申请短时 GPU 加速。
- NVK 复用池化图像的 GPU 虚拟地址，减少重复映射。内核侧减少 KMS 空转和锁竞争，改善显示队列、显存池复用和翻页等待。

## 下载与手动更新

下载 `smoother-edition.tar.gz`，解压后按包内的《安装说明》操作。发布包用于更新已经能正常启动并加载 Metal 的 NullMoth v3.1 环境，沿用现有 OpenCore 配置和 NVIDIA 固件。包内提供 macOS 15 和 26 各自的 NVAccel，请按系统主版本选择。更新前请保留当前驱动和辅助内核集合的还原点。详见 [手动安装与恢复](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/smoother-v1.6/docs/MANUAL-INSTALL.md)。

## 实测范围

- 在 RTX 4060 Laptop（AD107）、macOS 26.7.1（25G241）和 3200×2000 HiDPI 直连内屏上完成手动安装验收，并恢复至安装前的驱动。测试使用 `kmutil create` 重建辅助内核集合。
- 此前同机的 V1.6 性能测试中，165 Hz 下四应用台前调度切换在开启内核优化后平均达到 **86.77 FPS**，关闭时为 **84.69 FPS**。[性能记录](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/smoother-v1.6/docs/PERFORMANCE.md)。
- 60 Hz 组进行的是四应用台前调度切换的 Low 帧测试。V1.6 在后台媒体转换和持续 GPU 负载下跑了三轮，平均 **1% Low 为 25.54 FPS**，**5% Low 为 28.31 FPS**。其中两轮的 1% Low 达到 **29.25 / 29.15 FPS**，且均未出现超过 41.67 ms 的帧间隔。[60 Hz Low 帧测试](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/smoother-v1.6/docs/PERFORMANCE.md#60-hz-low-帧测试)。
- macOS 15、其他显卡型号和外接显示器，此版本未做真机测试。AMD 显卡及 AMD 核显相关路径，此版本不做测试。

## 致谢

感谢 NullMoth 提供驱动基线，感谢 omarallsharkawy 的 LOQ 优化及 januory 的 v3.1 改动。各组件的来源、署名和许可证见 [组件来源和许可证](https://github.com/CodeBH0/nvidia-macos-driver-smoother-edition/blob/smoother-v1.6/docs/PROVENANCE.md)。
