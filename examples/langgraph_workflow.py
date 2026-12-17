"""Route a LangGraph workflow on a validated triage decision.

The triage node awaits a wrapped chat model and stores the validated
``Triage`` value in graph state; a conditional edge routes on its
``priority`` field.

Run it with ``uv run python examples/langgraph_workflow.py``.
"""

from __future__ import annotations

import asyncio
from typing import Literal

from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from _shared import banner, chat_model
from xstructured import ParserRequest, RunnableRequest, with_xstructured_output

SCRIPTED_REPLY = (
    "This is a customer-facing outage in one region.\n"
    "<xstructured>"
    '{"priority": "critical", "team": "payments", '
    '"summary": "Checkout fails for every customer in the EU."}'
    "</xstructured>"
)


class Triage(BaseModel):
    """The routing decision for an incoming request."""

    priority: Literal["low", "high", "critical"]
    team: str
    summary: str


class WorkflowState(BaseModel):
    """Graph state."""

    request: str
    triage: Triage | None = None
    action: str = ""


def route(state: WorkflowState) -> Literal["page_on_call", "open_ticket"]:
    return (
        "page_on_call"
        if state.triage and state.triage.priority == "critical"
        else "open_ticket"
    )


def page_on_call(state: WorkflowState) -> dict[str, str]:
    team = state.triage.team if state.triage else "unknown"
    return {"action": f"Paged the {team} on-call engineer"}


def open_ticket(state: WorkflowState) -> dict[str, str]:
    team = state.triage.team if state.triage else "triage"
    return {"action": f"Opened a ticket in the {team} queue"}


async def main() -> None:
    async with chat_model(SCRIPTED_REPLY) as model:
        triage = with_xstructured_output(
            RunnableRequest(runnable=model, parser=ParserRequest(target=Triage))
        )

        async def triage_request(state: WorkflowState) -> dict[str, Triage]:
            result = await triage.ainvoke([HumanMessage(state.request)])
            return {"triage": result.structured}

        graph = StateGraph(WorkflowState)
        graph.add_node("triage", triage_request)
        graph.add_node("page_on_call", page_on_call)
        graph.add_node("open_ticket", open_ticket)
        graph.add_edge(START, "triage")
        graph.add_conditional_edges("triage", route)
        graph.add_edge("page_on_call", END)
        graph.add_edge("open_ticket", END)
        workflow = graph.compile()

        final = await workflow.ainvoke(
            {"request": "Checkout is failing for every customer in the EU."}
        )

    banner("LangGraph incident triage")
    print(f"Triage: {final['triage']!r}")
    print(f"Action: {final['action']}")


if __name__ == "__main__":
    asyncio.run(main())
