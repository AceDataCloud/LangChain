# Midjourney Toolkit for LangChain

<img src="https://raw.githubusercontent.com/AceDataCloud/MidjourneyDify/b201468a2a0817f4c7fcb8db7af08fb96ae8569c/_assets/icon.png" width="64" height="64" alt="Midjourney" />

Submit a Midjourney image generation request and retrieve the original task through Ace Data Cloud. [简体中文](https://github.com/AceDataCloud/LangChain/blob/main/packages/midjourney/readme/README_zh_Hans.md)

## Install

Use Python 3.10+. When the release is available on PyPI, install the exact package version.

```bash
python -m pip install langchain-midjourney-acedatacloud==0.1.0
```

To install from an AceDataCloud/LangChain checkout, run:

```bash
python -m pip install ./packages/midjourney
```

Copy the raw application API key from the [Applications console](https://platform.acedata.cloud/console/applications) and set `ACEDATACLOUD_API_TOKEN` in your environment. If you restrict allowed APIs, allow `/midjourney/imagine` and `/midjourney/tasks`.

## Submit and retrieve the same task

`MidjourneyToolkit(client=AceAPIClient())` exposes only `midjourney_retrieve_task`. Set `include_generation=True` after reviewing current prices and authorizing generation. Running the following example submits one paid generation.

```python
from langchain_acedatacloud import AceAPIClient
from langchain_midjourney_acedatacloud import MidjourneyToolkit

kit = MidjourneyToolkit(client=AceAPIClient(), include_generation=True)
generate, retrieve = kit.get_tools()
submission = generate.invoke(
    {
        "prompt": "A paper boat on a moonlit river, watercolor",
        "version": "8.2",
    }
)
task_id = submission["task_id"]
result = retrieve.invoke({"task_id": task_id})
print(result["status"], result["terminal"], result["media_urls"])
```

Query the same `task_id` again later when `terminal` is false. Once the task is terminal, inspect `status` and final HTTPS URLs in `media_urls`. Both tools also support `ainvoke`. The toolkit submits once per generation invocation and preserves the original task ID for retrieval.

This toolkit covers Imagine on V8.1 and V8.2. V8.2 supports Fast, Relax, Turbo, HD, and quality levels `"1"` and `"2"`. V8.1 supports Fast, Relax, and HD with quality omitted. Keep any version, HD, and quality flags in the prompt consistent with the structured arguments. For the original full-size image URL, read `result["raw"]["response"]["raw_image_url"]` when present.

[Public API guide](https://platform.acedata.cloud/documents/midjourney-imagine) · [Usage history](https://platform.acedata.cloud/console/usages) · [Release status](https://github.com/AceDataCloud/LangChain/blob/main/RELEASE_STATUS.md)
