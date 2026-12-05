# DLSS 4 与 4.5 支持源码

`plugin/dlss/` 和本目录提供兼容层与缓存工具。NVK 通过 `nvk/dlss/patch_dlss_cache.py` 接入内核缓存，缓存条目按 PTX 对象内容与目标 SM 查找。NVIDIA 的专有 DLSS 文件由用户按官方许可另行取得。本目录用于分析和构建开放组件。
