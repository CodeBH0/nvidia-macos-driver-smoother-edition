# 完整包安装与卸载

`smoother-edition-3.4.1-r2-full.tar.gz` 是完整发行包：以上游 NullMoth v3.4.1 完整包为底，替换本仓库优化的内核驱动、Metal 插件、翻译器、NVK 和 LLVM 运行库，保留其余全部随包组件。包内包含：

- 四个 NVIDIA kext：NVRM、NVRMFB、NVRMAGDC，以及按 macOS 版本选择的 NVAccel；若携带 `NMTrustList.plist` 模板，安装脚本会自动生成对应的 `NMTrustList.kext` 代码签名白名单；
- macOS 26 上的 NMXAudio 音频驱动（只有检测到 HD Audio 控制器时才安装）；
- Metal 插件、AIR 翻译器、打包的 LLVM 运行库和十个视频编解码库；
- NVK、`libvulkan_nouveau.dylib` 和上游的 Vulkan loader；
- 随包携带的 NMGopFB、NMHDA、NMIntelFB、NMKbdBacklight、NMSMN kext，GPU boost、RyzenAdj、DLSS 工具、Safari 复制脚本和固件提取工具；
- 固件获取、安装、卸载、运行时检查和 SHA256SUMS 校验脚本。

随包携带的组件不等于全部自动安装：`install.sh` 只安装四个 NVIDIA kext，并在 macOS 26 且存在 HD Audio 控制器时安装 NMXAudio。其他 kext 和工具供 1401 Mac App 或上游安装流程按需使用。

本轮发布只做了静态校验（代码签名、SHA256SUMS、Mach-O 部署版本、包结构、AIR 解码探针），未做真机安装或卸载测试。

## 先用 1401 配置 EFI 和恢复入口

1. 使用 1401 Mac App 配置当前启动 macOS 的 OpenCore EFI。有多个 EFI 分区时，在 1401 中核对实际启动的分区。
2. 重启进入同一套 OpenCore，确认启动菜单中出现 **1401: Remove NVIDIA driver**。恢复入口出现后，才可开始清洁安装。
3. 如果 1401 同时安装了上游驱动，或系统已有其他 NVIDIA 驱动，先用原发行版提供的系统驱动卸载脚本清理，再重启确认这个恢复入口仍在。

使用 1401 的恢复入口会移除驱动并恢复原 OpenCore 配置。若已使用该入口，先重新完成 EFI 配置并确认恢复入口出现。详见 [NullMoth v3.4.1 的 1401 说明](https://github.com/nullmoth/nvidia-macos-driver/blob/v3.4.1/README.md#1401-mac-app-recommended)。

## 检查 macOS 与 OpenCore 设置

支持的构建目标为 x86_64 macOS 15 和 26。完成 1401 的 EFI 配置后，检查以下设置。

- `boot-args` 包含 `nvfb=1 nvaccel=1 nvfbheads=4 -nvkmsnosmooth amfi_get_out_of_my_way=0x1 amfi=0x80 ipc_control_port_options=0`（如需开启 10-bit 色深与实验性 HDR10，可额外加入 `nvfb10bit=1 nvfbhdr=1 nvfb30bitexp=1`）。
- `csr-active-config` 包含 `0x0A43`（OpenCore Data 示例 `430A0000`），`SecureBootModel` 为 `Disabled`。
- 在 OpenCore 启用 Lilu 和 AMFIPass。驱动脚本会将四个 NVIDIA kext 装入系统辅助内核集合。
- PC 上确认 BIOS 的 Above 4G Decoding 已启用、CSM 已关闭。使用 WhateverGreen 的机器按上游说明设置 `gfxrst=4`。具体硬件及 OpenCore 条件见 [NullMoth v3.4.1 安装说明](https://github.com/nullmoth/nvidia-macos-driver/blob/v3.4.1/README.md)。

## 清洁安装

确认已清理旧驱动，且 OpenCore 菜单中的 1401 恢复入口仍在，再解压并安装完整包。

```sh
tar -xzf smoother-edition-3.4.1-r2-full.tar.gz
cd pkgroot
shasum -a 256 --strict -c SHA256SUMS --quiet
sudo ./install.sh
```

脚本选择对应 macOS 的 NVAccel，获取固件并重建 AuxKC。离线安装时，把已经下载的 NVIDIA 官方 `NVIDIA-Linux-x86_64-620.70.06.run` 传给 `NULLMOTH_FW_RUN`。

```sh
sudo env NULLMOTH_FW_RUN=/绝对路径/NVIDIA-Linux-x86_64-620.70.06.run ./install.sh
```

安装成功后手动重启。若系统提示批准内核扩展，按提示操作后再次重启。可通过 `kmutil showloaded --list-only` 和 `system_profiler SPDisplaysDataType` 检查驱动。

## 卸载

先进入解压后的 `pkgroot`。

```sh
sudo ./uninstall.sh
```

脚本移除驱动和本包安装的运行时文件，包括 macOS 26 上安装的 NMXAudio，更新辅助内核集合。完成后手动重启。若启动后无法使用桌面，可在 OpenCore 菜单选择 **1401: Remove NVIDIA driver**，或通过 `-nvoff` 启动后执行包内卸载脚本。

## 已有 NullMoth v3.4.1 环境

可直接使用增量包，只替换优化过的驱动组件。见 [增量包手动安装与恢复](MANUAL-INSTALL.md)。
