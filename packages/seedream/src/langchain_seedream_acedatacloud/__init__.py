"""Seedream by Ace Data Cloud: typed LangChain tools."""

from typing import ClassVar, Literal

from langchain_acedatacloud.tools import (
    AceRetrieveTool,
    AceServiceToolkit,
    AceSubmitTool,
    StrictInput,
)
from pydantic import AnyHttpUrl, BaseModel, Field, model_validator

SeedreamModel = Literal[
    "doubao-seedream-5-5-261028",
    "doubao-seedream-5-0-flash-260915",
    "doubao-seedream-5-0-pro-260628",
    "doubao-seedream-5-0-lite-260128",
    "doubao-seedream-4-5-251128",
    "doubao-seedream-4-0-250828",
]
_PRESET_SIZES = {
    "doubao-seedream-5-5-261028": {"1K", "1.5K", "2K"},
    "doubao-seedream-5-0-flash-260915": {"1K", "1.5K", "2K"},
    "doubao-seedream-5-0-pro-260628": {"1K", "1.5K", "2K"},
    "doubao-seedream-5-0-lite-260128": {"2K", "3K", "4K"},
    "doubao-seedream-4-5-251128": {"2K", "4K"},
    "doubao-seedream-4-0-250828": {"1K", "2K", "4K"},
}


class SeedreamInput(StrictInput):
    prompt: str = Field(min_length=1, description="Describe the image or the edit to apply.")
    model: SeedreamModel = "doubao-seedream-5-0-lite-260128"
    size: str | None = Field(
        default=None,
        pattern=r"^(1K|1\.5K|2K|3K|4K|[1-9][0-9]*x[1-9][0-9]*)$",
        description="A model-specific resolution tier or widthxheight in pixels.",
    )
    image_urls: list[AnyHttpUrl] | None = Field(
        default=None,
        min_length=1,
        max_length=10,
        description="Optional public source image URLs for a reference-based generation or edit.",
    )

    @model_validator(mode="after")
    def validate_size(self):
        if self.size and self.size.endswith("K") and self.size not in _PRESET_SIZES[self.model]:
            supported = ", ".join(sorted(_PRESET_SIZES[self.model]))
            raise ValueError(f"{self.model} supports these resolution tiers: {supported}")
        return self


class SeedreamGenerate(AceSubmitTool):
    name: str = "seedream_generate_image"
    description: str = (
        "Submit one paid Seedream image generation or reference image edit. "
        "Use the returned task ID to retrieve its result."
    )
    args_schema: type[BaseModel] = SeedreamInput
    endpoint: ClassVar[str] = "/seedream/images"

    def payload(self, args):
        payload = {**super().payload(args), "response_format": "url", "stream": False}
        images = payload.pop("image_urls", None)
        if images:
            payload["image"] = [str(url) for url in images]
        return payload


class SeedreamRetrieveTask(AceRetrieveTool):
    name: str = "seedream_retrieve_task"
    description: str = (
        "Query an existing Seedream task by its original ID without submitting generation."
    )
    endpoint: ClassVar[str] = "/seedream/tasks"


class SeedreamToolkit(AceServiceToolkit):
    """Seedream generation and same-ID retrieval. Generation requires application opt-in."""

    submit_tool: ClassVar[type[AceSubmitTool]] = SeedreamGenerate
    retrieve_tool: ClassVar[type[AceRetrieveTool]] = SeedreamRetrieveTask
