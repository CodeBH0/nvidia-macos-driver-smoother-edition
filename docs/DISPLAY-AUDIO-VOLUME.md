# 显示音频音量与静音

> 显示音频音量和静音，此版本未做测试。

`kexts/NMHDA/nmhda_volume.cpp` 为 AppleHDA 显示音频引擎接入软件增益。实验开关 `nmhdavol=1` 默认关闭。可用 `sysctl debug.nmhda` 查看引擎匹配与控制注册，再用 `python3 tools/test_nmhda_gain.py` 验证增益计算。

真机复测时要同时检查静音、恢复后音量以及设备重连后控制是否仍正确附着。
