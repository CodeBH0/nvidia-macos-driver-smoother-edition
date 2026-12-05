# NVRMFB 连接器热插拔

> 外接显示器热插拔，此版本未做测试。

热插拔事件会更新连接状态，通知 IOFramebuffer，然后重新探测 EDID。Smoother Edition 把耗时的 AUX 与 EDID 探测移出主要显示锁，并在拓扑未变化时跳过重复音频重建。停止设备前会取消延迟回调，避免设备释放后仍执行 `reflip()`。

开发检查可运行 `python3 tools/test_nvrmfb_hotplug_lifecycle.py`。
