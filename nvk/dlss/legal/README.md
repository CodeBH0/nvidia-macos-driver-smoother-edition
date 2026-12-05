# DLSS 内核缓存链接器

这里保存 CUDA ELF 重定位、SM70 编码与链接器自测的实现资料。`cubin_relocs.py` 处理重定位，`nak_stub.py` 与 `sm70_encode.rs` 提供测试与指令编码。使用 `link_selftest` 对照本地合成对象，再通过 `nvk/dlss/patch_dlss_cache.py` 把开放实现接入 Mesa。
