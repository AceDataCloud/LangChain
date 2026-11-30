# 在 LangChain 中使用 Wan

Wan 3 可使用纯文本、首尾帧或参考素材。使用素材时，在 `media` 中传入带有类型和 URL 的对象。Wan 2.6 的图生视频用 `image_url`，视频参考用 `reference_video_urls`。默认模型是 `wan2.6-t2v`。

用 Python 3.10 或更新版本从[作者发行](https://github.com/AceDataCloud/LangChain/releases/tag/wan-v0.1.0)安装。

```bash
python -m pip install https://github.com/AceDataCloud/LangChain/releases/download/wan-v0.1.0/langchain_wan_acedatacloud-0.1.0-py3-none-any.whl
```

在 [Ace Data Cloud 应用控制台](https://platform.acedata.cloud/console/applications) 复制应用的 API Key，设置环境变量 `ACEDATACLOUD_API_TOKEN`。如果密钥限制了 API，请允许 `/wan/videos` 和 `/wan/tasks`。

`WanToolkit` 默认只提供 `wan_retrieve_task`。查阅当前价格并授权生成后，可传入 `include_generation=True` 启用 `wan_generate_video`。每次调用生成工具提交一次并返回 `task_id`。继续通过查询工具使用同一个 `task_id`，当 `terminal` 为真时检查状态和结果链接。

[完整 Python 示例](../README.md) · [API 指南](https://docs.acedata.cloud/en/guides/wan/wan_videos) · [发布状态](../../../RELEASE_STATUS.md)
