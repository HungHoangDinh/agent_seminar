from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from state import FlightSearchState
from nodes import (
    validate_node,
    parse_node,
    check_missing_info_node,
    ask_user_node,
    search_flight_node,
    select_best_flight_node,
    response_node,
)
memory = InMemorySaver()

# ===== ROUTE FUNCTIONS =====


def route_validate(state: FlightSearchState) -> str:
    if state.get("final_answer") and not state.get("is_valid"):
        return "response_node"
    return "parse_node"


def route_parse(state: FlightSearchState) -> str:
    if state.get("is_error"):
        return "response_node"
    return "check_missing_info_node"


def route_check_missing(state: FlightSearchState) -> str:
    if state.get("need_more_info"):
        return "ask_user_node"
    if state.get("is_error"):
        return "response_node"
    return "search_flight_node"


def route_ask_user(state: FlightSearchState) -> str:
    if state.get("is_error"):
        return "response_node"
    return "parse_node"


def route_search(state: FlightSearchState) -> str:
    if not state.get("flight_results") or state.get("is_error"):
        return "response_node"
    return "select_best_flight_node"


# ===== BUILD GRAPH =====


def build_graph(memory=InMemorySaver()) -> StateGraph:
    builder = StateGraph(FlightSearchState)

    builder.add_node("validate_node", validate_node)
    builder.add_node("parse_node", parse_node)
    builder.add_node("check_missing_info_node", check_missing_info_node)
    builder.add_node("ask_user_node", ask_user_node)
    builder.add_node("search_flight_node", search_flight_node)
    builder.add_node("select_best_flight_node", select_best_flight_node)
    builder.add_node("response_node", response_node)

    builder.add_edge(START, "validate_node")
    builder.add_conditional_edges("validate_node", route_validate, ["parse_node", "response_node"])
    builder.add_conditional_edges("parse_node", route_parse, ["check_missing_info_node", "response_node"])
    builder.add_conditional_edges("check_missing_info_node", route_check_missing, ["ask_user_node", "search_flight_node", "response_node"])
    builder.add_conditional_edges("ask_user_node", route_ask_user, ["parse_node", "response_node"])
    builder.add_conditional_edges("search_flight_node", route_search, ["response_node", "select_best_flight_node"])
    builder.add_edge("select_best_flight_node", "response_node")
    builder.add_edge("response_node", END)

    
    return builder.compile(checkpointer=memory)


graph = build_graph(memory=memory)


# ===== CHAT FUNCTION =====


def chat(message: str, thread_id: str = "1") -> str:
    result = graph.invoke(
        {"user_input": message},
        config={"configurable": {"thread_id": thread_id}},
    )

    if "__interrupt__" in result:
        interrupt_value = result["__interrupt__"][0].value
        if isinstance(interrupt_value, list):
            return interrupt_value[0]["text"]
        return str(interrupt_value)

    return result.get("final_answer", "")


def resume(answer: str, thread_id: str = "1") -> str:
    result = graph.invoke(
        Command(resume=answer),
        config={"configurable": {"thread_id": thread_id}},
    )

    if "__interrupt__" in result:
        interrupt_value = result["__interrupt__"][0].value
        if isinstance(interrupt_value, list):
            return interrupt_value[0]["text"]
        return str(interrupt_value)

    return result.get("final_answer", "")
