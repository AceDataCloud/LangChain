"""Midjourney by Ace Data Cloud: typed LangChain tools."""

from typing import ClassVar, Literal

from langchain_acedatacloud.tools import (
    AceRetrieveTool,
    AceServiceToolkit,
    AceSubmitTool,
    StrictInput,
)
from pydantic import BaseModel, Field, model_validator


class MidjourneyInput(StrictInput):
    prompt: str = Field(min_length=1, description="Describe the image to generate.")
    version: Literal["8.1", "8.2"] = "8.2"
    mode: Literal["fast", "relax", "turbo"] = "fast"
    hd: bool = Field(default=False, description="Generate in the HD tier.")
    quality: Literal["1", "2"] | None = Field(
        default=None, description="Quality setting for version 8.2; omit for 8.1."
    )

    @model_validator(mode="after")
    def validate_version_parameters(self):
        if self.version == "8.1" and (self.mode == "turbo" or self.quality is not None):
            raise ValueError("Version 8.1 accepts fast or relax mode and requires omitting quality")
        return self


class MidjourneyGenerate(AceSubmitTool):
    name: str = "midjourney_generate_image"
    description: str = (
        "Submit one paid Midjourney Imagine image generation. "
        "Use the returned task ID to retrieve its result."
    )
    args_schema: type[BaseModel] = MidjourneyInput
    endpoint: ClassVar[str] = "/midjourney/imagine"

    def payload(self, args):
        return {**super().payload(args), "action": "generate"}


class MidjourneyRetrieveTask(AceRetrieveTool):
    name: str = "midjourney_retrieve_task"
    description: str = (
        "Query an existing Midjourney task by its original ID without submitting generation."
    )
    endpoint: ClassVar[str] = "/midjourney/tasks"


class MidjourneyToolkit(AceServiceToolkit):
    """Midjourney Imagine and same-ID retrieval. Generation requires application opt-in."""

    submit_tool: ClassVar[type[AceSubmitTool]] = MidjourneyGenerate
    retrieve_tool: ClassVar[type[AceRetrieveTool]] = MidjourneyRetrieveTask
