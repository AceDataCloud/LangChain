# 在 LangChain 中使用 Veo

可使用文本、按首尾顺序排列的一到两张参考图，或 `veo31-fast-ingredients` 所需的一到三张素材图。省略 `resolution` 时使用 720p。`4k` 适用于 `veo31`。

用 Python 3.10 或更新版本从[作者发行](https://github.com/AceDataCloud/LangChain/releases/tag/veo-v0.1.0)安装。

```bash
python -m pip install https://github.com/AceDataCloud/LangChain/releases/download/veo-v0.1.0/langchain_veo_acedatacloud-0.1.0-py3-none-any.whl
```

在 [Ace Data Cloud 应用控制台](https://platform.acedata.cloud/console/applications) 复制应用的 API Key，设置环境变量 `ACEDATACLOUD_API_TOKEN`。如果密钥限制了 API，请允许 `/veo/videos` 和 `/veo/tasks`。

`VeoToolkit` 默认只提供 `veo_retrieve_task`。查阅当前价格并授权生成后，可传入 `include_generation=True` 启用 `veo_generate_video`。每次调用生成工具提交一次并返回 `task_id`。继续通过查询工具使用同一个 `task_id`，当 `terminal` 为真时检查状态和结果链接。

[完整 Python 示例](../README.md) · [API 指南](https://docs.acedata.cloud/en/guides/veo/veo_videos) · [发布状态](../../../RELEASE_STATUS.md)
