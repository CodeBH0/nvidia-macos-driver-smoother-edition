# 显示音频端口映射

> HDMI 和 DisplayPort 音频端口映射，此版本未做测试。

HDMI 或 DisplayPort 音频通过与显示头对应的 HDA 路径输出。上游实验组件 `NMHDA` 接入 Apple 音频栈，NVRMFB 发布的显示信息用于把活动音频端点对应到显示连接器。排查时逐个插拔端口，记录显示是否被识别、音频输出设备是否随连接变化，以及声音是否实际播放。

输出音量与静音另见 [显示音频音量](DISPLAY-AUDIO-VOLUME.md)。
