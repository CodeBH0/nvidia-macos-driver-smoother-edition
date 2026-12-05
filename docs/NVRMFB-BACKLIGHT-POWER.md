# NVRMFB 内屏背光

> 内屏亮度的保存与恢复，此版本未做测试。

驱动在显示链路上处理背光请求，并把亮度写入 NVRAM 的 `nullmoth-backlight`。若固件启用 `DisableVariableWrite`，重启后可能读到原有亮度。可通过 `debug.nvrmfb_backlight_restore` 检查恢复接口。驱动已经收到用户的亮度调整时，会保留这次调整。

开发检查可运行 `tools/check_nvrmfb_backlight_target.py` 和 `tools/test_nvrmfb_backlight_persistence.py`。
