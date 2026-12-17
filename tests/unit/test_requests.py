"""Runtime contract of request-based entry points."""

import inspect
from typing import Any

import pytest
from pydantic import ValidationError

from tests.support import Answer
from xstructured import (
    EnvelopeScanner,
    EnvelopeSpec,
    MessageTextExtractor,
    ParseRequest,
    ParserRequest,
    StreamDecoder,
    StructuredParser,
    XStructuredOutputParser,
    XStructuredRunnable,
    canonical_schema_json,
    fingerprint_schema,
    inspect_named_schemas,
    inspect_schema,
    schema_instructions,
    with_xstructured_output,
)
from xstructured.agents import XStructuredMiddleware


@pytest.mark.parametrize(
    "operation",
    [
        EnvelopeScanner,
        EnvelopeSpec.wrap,
        MessageTextExtractor,
        StreamDecoder,
        StructuredParser,
        StructuredParser.parse,
        StructuredParser.parse_payload,
        XStructuredMiddleware,
        XStructuredOutputParser,
        XStructuredRunnable,
        canonical_schema_json,
        fingerprint_schema,
        inspect_named_schemas,
        inspect_schema,
        schema_instructions,
        with_xstructured_output,
    ],
)
def test_configured_operations_accept_one_request(operation: Any) -> None:
    assert tuple(
        name
        for name in inspect.signature(operation).parameters
        if name != "self"
    ) == ("request",)


def test_parser_request_rejects_coercion_unknown_fields_and_mutation() -> None:
    with pytest.raises(ValidationError, match="bool_type"):
        ParserRequest.model_validate({"target": Answer, "multiple": "yes"})
    with pytest.raises(ValidationError, match="extra_forbidden"):
        ParserRequest.model_validate({"target": Answer, "mutliple": True})

    request = ParserRequest(target=Answer)
    with pytest.raises(ValidationError, match="frozen_instance"):
        request.multiple = True  # type: ignore[read-only]


def test_invalid_parse_request_does_not_render_response_data() -> None:
    with pytest.raises(ValidationError, match="string_type") as exc:
        ParseRequest.model_validate({"text": b"private response data"})
    assert "private response data" not in str(exc.value)
