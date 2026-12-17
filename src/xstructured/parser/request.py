"""Inputs for configuring and calling the structured parser."""

from __future__ import annotations

from typing import Any, Literal, overload

from pydantic import BaseModel, ConfigDict, Field, InstanceOf, TypeAdapter

from xstructured.contracts import JsonDecoder, RecoveryStrategy
from xstructured.core.config import ParserConfig
from xstructured.envelope.spec import EnvelopeSpec
from xstructured.schema.introspection import UNSET, SchemaInfo, SchemaTarget
from xstructured.schema.named import NamedSchemas, NamedSchemaTargets
from xstructured.schema.options import SchemaOptions

__all__ = ["ParseRequest", "ParserRequest"]


class ParserRequest[T](BaseModel):
    """Schema, envelope mode, limits and extension points for a parser.

    The schema may be a Pydantic target, an inspected schema, or named targets.
    """

    model_config = ConfigDict(
        strict=True, frozen=True, extra="forbid", arbitrary_types_allowed=True
    )

    target: Any = Field(repr=False)
    config: ParserConfig = Field(default_factory=ParserConfig)
    envelope: EnvelopeSpec | None = None
    multiple: bool = False
    multiple_envelopes: bool = False
    schema_options: InstanceOf[SchemaOptions] | None = None
    recovery: RecoveryStrategy | None = None
    decoder: JsonDecoder | None = None

    @overload
    def __init__[S](
        self: ParserRequest[S],
        *,
        target: type[S],
        config: ParserConfig = ...,
        envelope: EnvelopeSpec | None = None,
        multiple: Literal[False] = False,
        multiple_envelopes: Literal[False] = False,
        schema_options: SchemaOptions | None = None,
        recovery: RecoveryStrategy | None = None,
        decoder: JsonDecoder | None = None,
    ) -> None: ...

    @overload
    def __init__[S](
        self: ParserRequest[list[S]],
        *,
        target: type[S],
        config: ParserConfig = ...,
        envelope: EnvelopeSpec | None = None,
        multiple: Literal[True],
        multiple_envelopes: Literal[False] = False,
        schema_options: SchemaOptions | None = None,
        recovery: RecoveryStrategy | None = None,
        decoder: JsonDecoder | None = None,
    ) -> None: ...

    @overload
    def __init__[S](
        self: ParserRequest[S],
        *,
        target: TypeAdapter[S],
        config: ParserConfig = ...,
        envelope: EnvelopeSpec | None = None,
        multiple: Literal[False] = False,
        multiple_envelopes: Literal[False] = False,
        schema_options: SchemaOptions | None = None,
        recovery: RecoveryStrategy | None = None,
        decoder: JsonDecoder | None = None,
    ) -> None: ...

    @overload
    def __init__[S](
        self: ParserRequest[list[S]],
        *,
        target: TypeAdapter[S],
        config: ParserConfig = ...,
        envelope: EnvelopeSpec | None = None,
        multiple: Literal[True],
        multiple_envelopes: Literal[False] = False,
        schema_options: SchemaOptions | None = None,
        recovery: RecoveryStrategy | None = None,
        decoder: JsonDecoder | None = None,
    ) -> None: ...

    @overload
    def __init__(
        self: ParserRequest[dict[str, Any]],
        *,
        target: NamedSchemaTargets | NamedSchemas,
        config: ParserConfig = ...,
        envelope: EnvelopeSpec | None = None,
        multiple: Literal[False] = False,
        multiple_envelopes: Literal[True],
        schema_options: SchemaOptions | None = None,
        recovery: RecoveryStrategy | None = None,
        decoder: JsonDecoder | None = None,
    ) -> None: ...

    @overload
    def __init__(
        self: ParserRequest[Any],
        *,
        target: SchemaTarget | SchemaInfo | NamedSchemaTargets | NamedSchemas,
        config: ParserConfig = ...,
        envelope: EnvelopeSpec | None = None,
        multiple: bool = False,
        multiple_envelopes: bool = False,
        schema_options: SchemaOptions | None = None,
        recovery: RecoveryStrategy | None = None,
        decoder: JsonDecoder | None = None,
    ) -> None: ...

    def __init__(self, **data: Any) -> None:
        super().__init__(**data)


class ParseRequest(BaseModel):
    """Text and optional per-call Pydantic validation context."""

    model_config = ConfigDict(
        strict=True, frozen=True, extra="forbid", hide_input_in_errors=True
    )

    text: str = Field(repr=False)
    context: Any = Field(default=UNSET, repr=False)
