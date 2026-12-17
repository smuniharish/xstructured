# Migrate to request objects

Configure each operation with one request object. Requests validate their
fields when created, reject unknown field names, and cannot be reassigned.
Configuration objects can be reused across integrations. Create a new request
to change its options.

## Parsing and wrapping

Move the schema into `ParserRequest.target`. Use `ParserRequest.config` for
limits and recovery settings; this replaces `parser_config` on integrations.
Envelope, payload mode, schema options, decoder, and recovery strategy also
belong to `ParserRequest`. The integration request carries its own settings,
such as an instruction renderer, observer, or repair configuration.

```python
from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel

from xstructured import (
    ParseRequest,
    ParserRequest,
    RunnableRequest,
    StructuredParser,
    with_xstructured_output,
)


class Reading(BaseModel):
    value: int


options = ParserRequest(target=Reading)
parser = StructuredParser(options)
reading = parser.parse(ParseRequest(text='{"value": 42}')).value

model = RunnableLambda(lambda _: '<xstructured>{"value": 42}</xstructured>')
chain = with_xstructured_output(RunnableRequest(runnable=model, parser=options))
```

For `parse` and `parse_payload`, pass `ParseRequest(text=..., context=...)`.
Omitting `context` still uses the schema's configured context; passing `None`
explicitly overrides it. LangChain's `invoke`, `ainvoke`, `stream`, and output
parser methods retain their LangChain signatures.

## Other entry points

| Operation | Request |
|---|---|
| `XStructuredOutputParser` | `OutputParserRequest(parser=options)` |
| `XStructuredMiddleware` | `MiddlewareRequest(parser=options)` from `xstructured.agents` |
| `StreamDecoder` | `StreamRequest(parser=parser, context=...)` |
| `EnvelopeScanner` | `EnvelopeScannerRequest(spec=..., max_payload_chars=...)` |
| `EnvelopeSpec.wrap` | `EnvelopeWrapRequest(payload=..., name=...)` |
| `MessageTextExtractor` | `MessageExtractorRequest(messages_key=..., nodes=(...))` |
| `ConservativeRecovery` | `RecoveryConfig(strip_markdown_fences=...)` |
| `inspect_schema` | `SchemaRequest(target=...)` |
| `inspect_named_schemas` | `NamedSchemaRequest(target=..., spec=...)` |
| `schema_instructions` | `InstructionRequest(target=..., envelope=...)` |
| `canonical_schema_json` | `CanonicalSchemaRequest(target=..., include_metadata=...)` |
| `fingerprint_schema` | `FingerprintRequest(target=..., algorithm=...)` |

Invalid request fields raise Pydantic's `ValidationError`. A valid request
whose response cannot be parsed still raises `ParseError` or one of its
subclasses. Extension points continue to use their existing abstract base
classes.
