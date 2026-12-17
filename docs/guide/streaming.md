<!-- docs-test: run -->

# Streaming

Calling `astream()` (or `stream()`) on a wrapped Runnable yields ordered
`StreamEvent` values while the model is still generating. Text can be shown immediately, and the
structured value is validated the moment its envelope closes.

![Streaming protocol](../assets/diagrams/streaming-protocol.png){ .diagram width="307" }

| Event | Meaning | Field |
| --- | --- | --- |
| `TEXT_DELTA` | Natural-language text outside the envelope | `text` |
| `STRUCTURED_START` | The opening delimiter arrived | |
| `STRUCTURED_DELTA` | Raw payload text inside the envelope | `text` |
| `STRUCTURED_END` | The envelope closed and the payload validated | `structured` |
| `RESULT` | The stream ended; emitted exactly once | `result` |

Every event has a zero-based `sequence` number. Concatenating the `TEXT_DELTA` texts gives
`result.content`; concatenating the `STRUCTURED_DELTA` texts gives the raw payload.

## Streaming a chat model

Here `ScriptedChatModel` from [`xstructured.testing`](testing.md) stands in for
a real chat model; like one, it streams its reply as message chunks.

```python
import asyncio

from pydantic import BaseModel

from xstructured import (
    StreamEventKind,
    XStructuredResult,
    with_xstructured_output,
)
from xstructured.testing import ScriptedChatModel
from xstructured import ParserRequest, RunnableRequest


class StatusUpdate(BaseModel):
    status: str
    next_step: str


reply = (
    "The deploy finished and all checks are green. "
    '<xstructured>{"status": "healthy", "next_step": "Promote to all regions."}'
    "</xstructured>"
)
wrapper = with_xstructured_output(
    RunnableRequest(
        runnable=ScriptedChatModel.of(reply),
        parser=ParserRequest(target=StatusUpdate),
    )
)


async def render(message: str) -> XStructuredResult[StatusUpdate]:
    async for event in wrapper.astream(message):
        if event.kind is StreamEventKind.TEXT_DELTA:
            print(event.text, end="")
        elif event.kind is StreamEventKind.STRUCTURED_END:
            print("\ncard:", event.structured)
        elif event.kind is StreamEventKind.RESULT:
            return event.result
    raise AssertionError("a stream always ends with a RESULT event")


final = asyncio.run(render("How did the deploy go?"))

expected = StatusUpdate(status="healthy", next_step="Promote to all regions.")
assert final.structured == expected
assert final.raw.text == reply  # Message chunks are merged into one AIMessage.
```

The final result matches what `ainvoke` returns, including the merged message's usage
metadata.

## Streaming inside a chain

Inside a composed chain the wrapper behaves like any other Runnable: when the chain is
streamed, it consumes the wrapped Runnable's stream and passes its final
`XStructuredResult` downstream, so every step receives exactly what `ainvoke` would
produce.

```python
from langchain_core.runnables import RunnableLambda
from xstructured import ParserRequest, RunnableRequest

chain = with_xstructured_output(
    RunnableRequest(
        runnable=ScriptedChatModel.of(reply),
        parser=ParserRequest(target=StatusUpdate),
    )
) | RunnableLambda(lambda result: result.structured.status)


async def statuses() -> list[str]:
    return [status async for status in chain.astream("How did it go?")]


assert asyncio.run(statuses()) == ["healthy"]
```

To stream protocol events, call `astream()` on the wrapper itself; wrap the whole chain if
you need a prompt in front of the model. `astream_events()` also surfaces both the
model's token events and the wrapper's protocol events.

## Decoding a stream yourself

`StreamDecoder` implements the protocol for any source of text chunks, for example a
provider SDK or a WebSocket:

```python
from xstructured import StreamDecoder, StructuredParser
from xstructured import ParserRequest
from xstructured import StreamRequest

decoder = StreamDecoder(
    StreamRequest(parser=StructuredParser(ParserRequest(target=StatusUpdate)))
)
events = []
for chunk in [
    "All good. <xstruc",
    'tured>{"status": "ok", ',
    '"next_step": "none"}</xs',
    "tructured>",
]:
    events.extend(decoder.feed(chunk))
decoder.finalize()

assert decoder.result.value == StatusUpdate(status="ok", next_step="none")
assert decoder.text == "All good. "
assert [event.kind for event in events][-1] is StreamEventKind.STRUCTURED_END
```

`finalize()` raises `ParseError` if the stream ended without a complete envelope, and the
decoder enforces the parser's input, envelope, and payload limits as chunks arrive.

## Limits of streaming

- Streaming requires an envelope; there is no recovery for a missing one.
- Repair is not attempted while streaming events, because events have already been
  delivered. Inside a composed chain, where only the final result is emitted, repair
  works as with `ainvoke`.
- Named envelopes (`multiple_envelopes=True`) cannot be streamed with `astream()`.
- Agents stream through LangGraph: use the agent's own `astream()` and read
  `structured_response` from the final state; see
  [Agents and Deep Agents](../integrations/agents.md).
