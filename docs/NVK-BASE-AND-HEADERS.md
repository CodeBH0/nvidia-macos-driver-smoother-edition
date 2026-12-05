# NVK 的 Mesa 基线与 NVIDIA 头文件

`nvk/MESA_BASE` 固定 Mesa 源码。构建脚本按版本选择补丁链。Smoother Edition 使用 3.1 链，在原基线补丁之后应用 LOQ、地址复用和低帧优化。额外试验补丁可用 `NVK_EXTRA_PATCHES` 追加。

NVK 用 610.57.04 的开放内核头文件，经 `ogkm-nvos-620.patch` 对齐接口。运行时的 RM 与 NVKMS 使用 620.70.06。可用 `tools/nvk_header_abi.py` 比较头文件 ABI。
