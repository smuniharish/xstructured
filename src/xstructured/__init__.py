"""Schema-guided structured output for LangChain v1 Runnables and agents.

``xstructured`` turns one model response into natural-language text plus a value
validated by Pydantic v2. Wrap any Runnable with `with_xstructured_output`, add
`XStructuredMiddleware` (``xstructured.agents``) to an agent, or use
`StructuredParser` and `StreamDecoder` directly on text you already have. Every
behavior is customizable through the abstract base classes in
`xstructured.contracts`.
"""

from importlib.metadata import version as _version

from .contracts import (
    AttributeValue,
    InstructionInjector,
    InstructionRenderer,
    JsonDecoder,
    Observation,
    Observer,
    OutputTextExtractor,
    RecoveryStrategy,
    RepairPromptBuilder,
)
from .core import (
    EnvelopeError,
    LimitExceededError,
    ParseError,
    ParserConfig,
    ParseResult,
    RecoveryConfig,
    RecoveryError,
    RepairConfig,
    RepairError,
    SchemaError,
    XStructuredError,
    XStructuredResult,
)
from .envelope import EnvelopeScanner, EnvelopeSpec, EnvelopeState, ScanEvent
from .envelope.scanner import EnvelopeScannerRequest
from .envelope.spec import EnvelopeWrapRequest
from .langchain import (
    CONTEXT_KEY,
    INSTRUCTIONS_MESSAGE_ID,
    DefaultRepairPrompt,
    MessageInstructionInjector,
    MessageTextExtractor,
    XStructuredOutputParser,
    XStructuredRunnable,
    with_xstructured_output,
)
from .langchain._messages import MessageExtractorRequest
from .langchain.request import OutputParserRequest, RunnableRequest
from .parser import (
    ConservativeRecovery,
    JsonSafetyError,
    StrictJsonDecoder,
    StructuredParser,
)
from .parser.request import ParseRequest, ParserRequest
from .schema import (
    DefaultInstructionRenderer,
    NamedSchemas,
    NamedSchemaSpec,
    NamedSchemaTargets,
    SchemaInfo,
    SchemaOptions,
    SchemaTarget,
    canonical_schema_json,
    fingerprint_schema,
    inspect_named_schemas,
    inspect_schema,
    schema_instructions,
)
from .schema.fingerprint import CanonicalSchemaRequest, FingerprintRequest
from .schema.instructions import InstructionRequest
from .schema.named import NamedSchemaRequest
from .schema.options import SchemaRequest
from .streaming import StreamDecoder, StreamEvent, StreamEventKind
from .streaming.decoder import StreamRequest

__version__ = _version("xstructured")

__all__ = [
    "CONTEXT_KEY",
    "INSTRUCTIONS_MESSAGE_ID",
    "AttributeValue",
    "CanonicalSchemaRequest",
    "ConservativeRecovery",
    "DefaultInstructionRenderer",
    "DefaultRepairPrompt",
    "EnvelopeError",
    "EnvelopeScanner",
    "EnvelopeScannerRequest",
    "EnvelopeSpec",
    "EnvelopeState",
    "EnvelopeWrapRequest",
    "FingerprintRequest",
    "InstructionInjector",
    "InstructionRenderer",
    "InstructionRequest",
    "JsonDecoder",
    "JsonSafetyError",
    "LimitExceededError",
    "MessageExtractorRequest",
    "MessageInstructionInjector",
    "MessageTextExtractor",
    "NamedSchemaRequest",
    "NamedSchemaSpec",
    "NamedSchemaTargets",
    "NamedSchemas",
    "Observation",
    "Observer",
    "OutputParserRequest",
    "OutputTextExtractor",
    "ParseError",
    "ParseRequest",
    "ParseResult",
    "ParserConfig",
    "ParserRequest",
    "RecoveryConfig",
    "RecoveryError",
    "RecoveryStrategy",
    "RepairConfig",
    "RepairError",
    "RepairPromptBuilder",
    "RunnableRequest",
    "ScanEvent",
    "SchemaError",
    "SchemaInfo",
    "SchemaOptions",
    "SchemaRequest",
    "SchemaTarget",
    "StreamDecoder",
    "StreamEvent",
    "StreamEventKind",
    "StreamRequest",
    "StrictJsonDecoder",
    "StructuredParser",
    "XStructuredError",
    "XStructuredOutputParser",
    "XStructuredResult",
    "XStructuredRunnable",
    "__version__",
    "canonical_schema_json",
    "fingerprint_schema",
    "inspect_named_schemas",
    "inspect_schema",
    "schema_instructions",
    "with_xstructured_output",
]
