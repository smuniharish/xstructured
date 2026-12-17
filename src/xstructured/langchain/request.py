"""Requests shared by the LangChain integrations."""

from typing import Any

from langchain_core.runnables import Runnable
from pydantic import BaseModel, ConfigDict, Field, model_validator

from xstructured.contracts import (
    InstructionInjector,
    InstructionRenderer,
    Observer,
    OutputTextExtractor,
    RepairPromptBuilder,
)
from xstructured.core.config import RepairConfig
from xstructured.envelope.spec import EnvelopeSpec
from xstructured.parser.request import ParserRequest

__all__ = ["OutputParserRequest", "RunnableRequest"]


class OutputParserRequest[T](BaseModel):
    """Parser configuration and format instruction renderer."""

    model_config = ConfigDict(
        strict=True, frozen=True, extra="forbid", arbitrary_types_allowed=True
    )

    parser: ParserRequest[T]
    renderer: InstructionRenderer | None = None


def _enveloped_parser_request[T](
    options: ParserRequest[T],
) -> tuple[ParserRequest[T], EnvelopeSpec]:
    config = options.config
    if not config.require_envelope:
        config = config.model_copy(update={"require_envelope": True})
    envelope = options.envelope or EnvelopeSpec()
    return options.model_copy(
        update={"config": config, "envelope": envelope}
    ), envelope


class _IntegrationRequest[T](OutputParserRequest[T]):
    inject_instructions: bool = True
    extractor: OutputTextExtractor | None = None
    repair_config: RepairConfig | None = None
    repair_prompt: RepairPromptBuilder | None = None
    observer: Observer | None = None
    name: str | None = None


class RunnableRequest[InputT, T](_IntegrationRequest[T]):
    """Runnable to wrap, plus parsing, prompting and optional repair settings."""

    runnable: Runnable[InputT, Any] = Field(repr=False)
    repair: Runnable[Any, Any] | None = Field(default=None, repr=False)
    injector: InstructionInjector | None = None

    @model_validator(mode="after")
    def _check_repair(self) -> "RunnableRequest[InputT, T]":
        if self.repair is None and (
            self.repair_config is not None or self.repair_prompt is not None
        ):
            raise ValueError(
                "repair_config and repair_prompt require a repair Runnable"
            )
        return self
