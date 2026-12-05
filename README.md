# NVIDIA macOS Driver — Smoother Edition

这是基于 NullMoth NVIDIA macOS Driver v3.1（`45040e97`）的个人性能优化 fork。驱动面向 x86_64 macOS 上的 NVIDIA GeForce Turing 及更新架构。性能验证主要在 RTX 4060 Laptop、macOS 26.7.1 和 3200×2000 HiDPI 内屏上完成。上游硬件记录见 [显卡支持](docs/CARD-SUPPORT.md)。

## 优化内容

- Metal 插件缩短 WindowServer 的资源导入与渲染提交路径，加入异步 IOSurface 上传、延迟开启动态渲染及按负载申请短时 GPU 加速。
- 修正 bindless 全量绑定路径遗漏的采样依赖，以及其他纹理、上传与队列同步问题。测试中的桌面马赛克已消除。
- NVK 复用池化图像的 GPU 虚拟地址，减少重新映射，并缩短 WindowServer 提交与状态提示的竞争路径。
- NVRM 减少 KMS 空转和 RM 中断下半部的锁竞争。NVAccel 并行跟踪 DisplayPipe 完成事件。NVRMFB 缩小显示锁范围并改善显存池复用。

165 Hz 下，V1.1 的四应用台前调度切换由安全模式的 46.7 FPS 提升到 81.4–81.9 FPS。V1.6 在另一组 165 Hz 测试中开启内核优化后达到 86.77 FPS。60 Hz 下的帧时间和测试负载见 [性能记录](docs/PERFORMANCE.md)。

## 下载与手动安装

发行物为 `tar.gz`。先阅读 [手动安装与恢复](docs/MANUAL-INSTALL.md)，在可正常启动的 NullMoth v3.1 环境上按说明更新。安装包、固件和 OpenCore 配置分别由用户管理。

## 文档

- [变更记录](CHANGELOG.md)
- [驱动架构](docs/HOW-IT-WORKS.md)
- [故障排查](docs/TROUBLESHOOTING.md)
- [从源码构建](DEVELOPING.md)
- [提交问题与改动](CONTRIBUTING.md)
- [组件来源和许可证](docs/PROVENANCE.md)

## 来源与致谢

驱动基线来自 [NullMoth](https://github.com/nullmoth/nvidia-macos-driver)。移植包含 [omarallsharkawy 的 LOQ 优化](https://github.com/omarallsharkawy/loq-perf/tree/c4abc33) 和 januory 的 3.1 改动。各组件的许可证及署名见 [LICENSE](LICENSE)、[NOTICE](NOTICE) 和 [licenses](licenses/)。
