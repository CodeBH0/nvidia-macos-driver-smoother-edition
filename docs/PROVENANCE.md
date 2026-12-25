# 组件来源

| 组件 | 来源与许可位置 |
|---|---|
| macOS 驱动、Metal 插件与构建逻辑 | NullMoth v3.4.1，`f2ca179`。见根目录 `LICENSE` 和 `NOTICE` |
| 社区优化与功能移植 | omarallsharkawy 的 `loq-perf`（`c4abc33`）、januory 的 3.1 改动，上游 PR #797（eoncn）、PR #799（Brucelaw0327，10-bit/HDR10）、PR #756/#757（Lamaaar，图标渲染与 mipmap 修复）、GeekAudio `5b75cd73fa`（embedded IOSurface 标脏），以及本 fork 的 WindowServer、NVK 和内核优化 |
| RM、NVKMS | NVIDIA Open GPU Kernel Modules 620.70.06，许可保存在 `licenses/NVIDIA-open-gpu-kernel-modules-COPYING.txt` |
| NVK、NAK | Mesa 固定基线与 `nvk/` 补丁，见 `licenses/Mesa-license.rst`、`licenses/nvk-rust-crates.txt` |
| AIR 翻译器 | metal2vulkan 及其包装层，见 `translator/LICENSE` 和 `licenses/translator-rust-crates.txt` |
| 视频编解码 | `vendor/nvenc/`，见 `licenses/mickys-nvenc-LICENSE.txt` |
| NVIDIA 固件 | 来源为 NVIDIA 官方驱动软件包，许可保存在 `licenses/NVIDIA-firmware-LICENCE.txt` |

完整的上游来源核查随基线提交保留，可通过 `git show f2ca179:docs/PROVENANCE.md` 查看。发行物随包附带源码树中的许可与署名。

完整实验包中用于解码 AIR 的 LLVM 运行库以独立构建产物加入，附带 LLVM 项目许可证。包内安装与卸载复用本仓库继承自 NullMoth 的脚本。发行结构参考 [HighDelay 的 NVK fork](https://github.com/HighDelay/nvidia-macos-driver-nvk)。
