# 构建与测试

构建机需要 macOS、Xcode 和支持 x86_64 目标的工具链。内核使用 NVIDIA Open GPU Kernel Modules 620.70.06，NVK 使用 610.57.04 的头文件和 `nvk/MESA_BASE` 指定的 Mesa。NVK 还需要 Meson、Ninja、LLVM、Rust 和 SPIR-V 工具。具体环境变量列在 `build/build_nvk.sh` 的文件头。

## 内核组件和 NVK

以绝对路径设置 `OGKM620_SOURCE`、`OGKM610_SOURCE`、`MESA_GIT` 和 `OUT`。副本与构建产物都放在 `OUT`。

```sh
mkdir -p "$OUT/rm"
bash build/build_rm620.sh "$OUT/rm" "$OGKM620_SOURCE"
bash build/build_kms620.sh "$OUT/rm"
NM_OGKM620="$OUT/rm/ogkm-620.70.06" NM_OGKM620_PRISTINE="$OGKM620_SOURCE" \
NM_OGKM610="$OGKM610_SOURCE" NM_MESA_GIT="$MESA_GIT" STEPS="nvrm fb accel agdc nvk" \
bash build/build_release_inputs.sh "$OUT/inputs"
```

`build/build_release_inputs.sh` 读取已提交的源码。macOS 15 与 26 各有一份 NVAccel，改动 VRAM 或 GPU VA ABI 后须与 NVRM、NVRMFB 同时重编。3.1 构建默认应用 LOQ、VA 复用与 60 Hz 低帧补丁。

## Metal 插件与翻译器

`build/build_plugin_release.sh` 和 `build/build_xlate_release.sh` 接收 Git 版本和输出目录，在配置好的构建机上产出插件与翻译器。脚本文件头列出远程构建环境。也可参照脚本中的 `xcrun clang` 和 `cargo build --locked --release --target x86_64-apple-darwin` 命令在本机编译。视频编解码库由 `build/build_nvencvt.sh` 构建。

## 打包与测试

使用 `build/package_manual_update.sh` 生成手动更新包，参数和依赖来自 [手动安装与恢复](docs/MANUAL-INSTALL.md)。上游的历史安装器与测试夹具保存在源码中，构建此发行物时只调用专用打包脚本。

```sh
python3 tools/run_all_tests.py
```

主机测试使用 Python、Xcode 和 Vulkan 头文件，部分测试还需已编译的翻译器或 NVIDIA 头文件。有历史对照的测试依赖相应的 Git 对象。真机验证用 [性能记录](docs/PERFORMANCE.md) 中的显示设置与负载复测。
