"""LangChain output parser for prompt | model | parser chains."""

from __future__ import annotations

from time import perf_counter
from typing import Any, override

from langchain_core.output_parsers import BaseOutputParser
from langchain_core.outputs import ChatGeneration, Generation
from langchain_core.runnables.config import ensure_config
from pydantic import PrivateAttr

from xstructured.core.result import XStructuredResult
from xstructured.parser.parser import StructuredParser
from xstructured.parser.request import ParseRequest
from xstructured.schema.fingerprint import (
    FingerprintRequest,
    fingerprint_schema,
)
from xstructured.schema.instructions import (
    InstructionRequest,
    schema_instructions,
)

from ._shared import build_result, remove_spans, validation_context
from .request import OutputParserRequest, _enveloped_parser_request

__all__ = ["XStructuredOutputParser"]


class XStructuredOutputParser(BaseOutputParser[XStructuredResult[Any]]):
    """Parse model output into an `XStructuredResult` inside a LangChain chain.

    Use it when the prompt is built separately, for example with a
    `ChatPromptTemplate` that includes `get_format_instructions()`. The
    validation context is read from ``config["configurable"]["xstructured_context"]``.
    Parsing is CPU-bound, so `ainvoke` parses on the event loop without a thread.

    Args:
        request: Parser configuration and format instruction renderer.

    Example:
        ```python
        import asyncio

        from langchain_core.prompts import ChatPromptTemplate
        from pydantic import BaseModel
        from xstructured import OutputParserRequest, XStructuredOutputParser
        from xstructured.testing import ScriptedChatModel
        from xstructured.parser.request import ParserRequest


        class Contact(BaseModel):
            name: str
            email: str


        parser = XStructuredOutputParser(
            OutputParserRequest(parser=ParserRequest(target=Contact))
        )
        prompt = ChatPromptTemplate.from_messages(
            [("system", "{format_instructions}"), ("human", "{text}")]
        ).partial(format_instructions=parser.get_format_instructions())
        model = ScriptedChatModel.of(
            'Found one. <xstructured>{"name": "Priya", '
            '"email": "priya@example.com"}</xstructured>'
        )


        async def main() -> None:
            chain = prompt | model | parser
            result = await chain.ainvoke(
                {"text": "Reach Priya at priya@example.com."}
            )
            assert result.structured == Contact(
                name="Priya", email="priya@example.com"
            )
            assert result.content == "Found one. "


        asyncio.run(main())
        ```
    """

    _parser: StructuredParser[Any] = PrivateAttr()
    _instructions: str = PrivateAttr()
    _fingerprint: str = PrivateAttr()

    def __init__(self, request: OutputParserRequest[Any]) -> None:
        super().__init__()
        options, envelope = _enveloped_parser_request(request.parser)
        self._parser: StructuredParser[Any] = StructuredParser(options)
        self._instructions = schema_instructions(
            InstructionRequest(
                target=self._parser.schema,
                envelope=envelope,
                multiple=options.multiple,
                multiple_envelopes=options.multiple_envelopes,
                renderer=request.renderer,
            )
        )
        self._fingerprint = fingerprint_schema(
            FingerprintRequest(target=self._parser.schema)
        )

    @property
    def parser(self) -> StructuredParser[Any]:
        """The parser used for every response."""
        return self._parser

    @property
    def schema_fingerprint(self) -> str:
        """SHA-256 fingerprint of the schema (see `fingerprint_schema`)."""
        return self._fingerprint

    @property
    @override
    def OutputType(self) -> type[XStructuredResult[Any]]:
        """`XStructuredResult`."""
        return XStructuredResult

    @property
    @override
    def _type(self) -> str:
        return "xstructured"

    @override
    def get_format_instructions(self) -> str:
        """Return the instructions to place in the prompt."""
        return self._instructions

    @override
    def parse(self, text: str) -> XStructuredResult[Any]:
        """Parse *text*.

        Raises:
            ParseError: If the text does not validate.
        """
        return self._parse(text, text)

    @override
    def parse_result(
        self, result: list[Generation], *, partial: bool = False
    ) -> XStructuredResult[Any]:
        """Parse the first generation, keeping its message as `XStructuredResult.raw`.

        Raises:
            ParseError: If the text does not validate.
        """
        del partial
        generation = result[0]
        raw = (
            generation.message
            if isinstance(generation, ChatGeneration)
            else generation.text
        )
        return self._parse(generation.text, raw)

    @override
    async def aparse_result(
        self, result: list[Generation], *, partial: bool = False
    ) -> XStructuredResult[Any]:
        return self.parse_result(result, partial=partial)

    @override
    async def aparse(self, text: str) -> XStructuredResult[Any]:
        return self.parse(text)

    def _parse(self, text: str, raw: Any) -> XStructuredResult[Any]:
        started = perf_counter()
        parsed = self._parser.parse(
            ParseRequest(text=text, context=validation_context(ensure_config()))
        )
        return build_result(
            fingerprint=self._fingerprint,
            raw=raw,
            raw_text=text,
            content=remove_spans(text, parsed.envelope_spans),
            parsed=parsed,
            envelope_count=len(parsed.envelope_spans),
            parse_duration=perf_counter() - started,
        )
