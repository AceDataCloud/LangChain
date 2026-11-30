"""Veo by Ace Data Cloud: typed LangChain tools."""

from typing import ClassVar, Literal

from langchain_acedatacloud.tools import (
    AceRetrieveTool,
    AceServiceToolkit,
    AceSubmitTool,
    StrictInput,
)
from pydantic import AnyHttpUrl, BaseModel, Field, model_validator


class VeoInput(StrictInput):
    prompt: str = Field(min_length=1, description="Describe the video to generate.")
    model: Literal["veo3", "veo3-fast", "veo31", "veo31-fast", "veo31-fast-ingredients"] = (
        "veo31-fast"
    )
    image_urls: list[AnyHttpUrl] | None = Field(
        default=None,
        min_length=1,
        max_length=3,
        description="Public first and optional last frame URLs, or one to three ingredient URLs.",
    )
    aspect_ratio: Literal["16:9", "9:16"] = "16:9"
    resolution: Literal["1080p", "4k", "gif"] | None = Field(
        default=None, description="Omit for default 720p. Select 4k only with veo31."
    )

    @model_validator(mode="after")
    def validate_model_parameters(self):
        if self.resolution == "4k" and self.model != "veo31":
            raise ValueError("4k requires the veo31 model")
        if self.model == "veo31-fast-ingredients":
            if not self.image_urls:
                raise ValueError("The ingredients model requires one to three image URLs")
        elif self.image_urls and len(self.image_urls) > 2:
            raise ValueError("Frame generation accepts at most two ordered image URLs")
        return self


class VeoGenerate(AceSubmitTool):
    name: str = "veo_generate_video"
    description: str = (
        "Submit one paid Veo video generation using text, frames, or ingredients. "
        "Use the returned task ID to retrieve its result."
    )
    args_schema: type[BaseModel] = VeoInput
    endpoint: ClassVar[str] = "/veo/videos"

    def payload(self, args):
        payload = super().payload(args)
        images = args.get("image_urls")
        if images:
            payload["image_urls"] = [str(url) for url in images]
        if args["model"] == "veo31-fast-ingredients":
            payload["action"] = "ingredients2video"
        else:
            payload["action"] = "image2video" if images else "text2video"
        return payload


class VeoRetrieveTask(AceRetrieveTool):
    name: str = "veo_retrieve_task"
    description: str = (
        "Query an existing Veo task by its original ID without submitting generation."
    )
    endpoint: ClassVar[str] = "/veo/tasks"


class VeoToolkit(AceServiceToolkit):
    """Veo generation and same-ID retrieval. Generation requires application opt-in."""

    submit_tool: ClassVar[type[AceSubmitTool]] = VeoGenerate
    retrieve_tool: ClassVar[type[AceRetrieveTool]] = VeoRetrieveTask
