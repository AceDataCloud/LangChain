# Veo Toolkit for LangChain

<img src="https://raw.githubusercontent.com/AceDataCloud/VeoDify/bba7352e46e66b3afd3b038d944003a26436743f/_assets/icon.jpg" width="64" height="64" alt="Veo" />

Submit a Veo video generation request and retrieve the original task through Ace Data Cloud. [简体中文](https://github.com/AceDataCloud/LangChain/blob/main/packages/veo/readme/README_zh_Hans.md)

## Install

Use Python 3.10+ and install the wheel from the [author release](https://github.com/AceDataCloud/LangChain/releases/tag/veo-v0.1.0).

```bash
python -m pip install https://github.com/AceDataCloud/LangChain/releases/download/veo-v0.1.0/langchain_veo_acedatacloud-0.1.0-py3-none-any.whl
```

To install from an AceDataCloud/LangChain checkout, run:

```bash
python -m pip install ./packages/veo
```

Copy the raw application API key from the [Applications console](https://platform.acedata.cloud/console/applications) and set `ACEDATACLOUD_API_TOKEN` in your environment. If you restrict allowed APIs, allow `/veo/videos` and `/veo/tasks`.

## Submit and retrieve the same task

`VeoToolkit(client=AceAPIClient())` exposes only `veo_retrieve_task`. Set `include_generation=True` after reviewing current prices and authorizing generation. Running the following example submits one paid generation.

```python
from langchain_acedatacloud import AceAPIClient
from langchain_veo_acedatacloud import VeoToolkit

kit = VeoToolkit(client=AceAPIClient(), include_generation=True)
generate, retrieve = kit.get_tools()
submission = generate.invoke(
    {
        "prompt": "A paper boat drifting down a quiet river",
        "model": "veo31-fast",
    }
)
task_id = submission["task_id"]
result = retrieve.invoke({"task_id": task_id})
print(result["status"], result["terminal"], result["media_urls"])
```

Query the same `task_id` again later when `terminal` is false. Once the task is terminal, inspect `status` and final HTTPS URLs in `media_urls`. Both tools also support `ainvoke`. The toolkit submits once per generation invocation and preserves the original task ID for retrieval.

Veo supports text-to-video, one or two ordered frames for image-to-video, and one to three references with `veo31-fast-ingredients`. The `resolution` parameter may be omitted for 720p. Select `4k` with `veo31`.

[Public API guide](https://docs.acedata.cloud/en/guides/veo/veo_videos) · [Usage history](https://platform.acedata.cloud/console/usages) · [Release status](https://github.com/AceDataCloud/LangChain/blob/main/RELEASE_STATUS.md)
