from langgraph.graph import START, StateGraph
from langgraph.prebuilt import tools_condition
from langgraph.checkpoint.memory import InMemorySaver
checkpointer=InMemorySaver()
from .nodes import (accomodation_expert,attractions_expert,
                    budget_expert,weather_expert,transportation_expert,supervisor)
from .state import AgentState
from .nodes import get_all_tool_nodes


def create_subagent_tool_router(tool_node_name: str):
    """Creates a routing function for a subagent that directs execution to its

    dedicated tool node if a tool call was emitted, or routes back to the
    supervisor if a text response was produced.
    
    """

    def router(state: AgentState):
        result=tools_condition(state)
        if result == "tools":
            return tool_node_name
        return "supervisor"

    return router




async def build_graph() -> StateGraph:
    """
    Asynchronously build the multi-agent travel planner graph.

    - Supervisor uses Command(goto=...) for dynamic routing. - Subagents return
    to Supervisor when finished, or route to their ToolNode when requesting
    tool calls.
    """
    tool_nodes=await get_all_tool_nodes()

    builder=StateGraph(AgentState)

    builder.add_node("supervisor",supervisor)
    builder.add_node("weather_expert",weather_expert)
    builder.add_node("accomodation_expert",accomodation_expert)
    builder.add_node("attractions_expert",attractions_expert)
    builder.add_node("transportation_expert",transportation_expert)
    builder.add_node("budget_expert",budget_expert)

    builder.add_node("budget_tools_node",tool_nodes["budget_tools_node"])
    builder.add_node("weather_tools_node",tool_nodes["weather_tools_node"])
    builder.add_node("attractions_tools_node",tool_nodes["attractions_tools_node"])
    builder.add_node("accommodation_tools_node",tool_nodes["accommodation_tools_node"])
    builder.add_node(
        "transportation_tools_node", tool_nodes["transportation_tools_node"]
    )


    builder.add_edge(START, "supervisor")

    subagents = [
        ("budget_expert", "budget_tools_node"),
        ("weather_expert", "weather_tools_node"),
        ("attractions_expert", "attractions_tools_node"),
        ("accommodation_expert", "accommodation_tools_node"),
        ("transportation_expert", "transportation_tools_node"),
    ]

    for agent_name, tool_node_name in subagents:
        builder.add_conditional_edges(
            agent_name,
            create_subagent_tool_router(tool_node_name),
            path_map={
                tool_node_name: tool_node_name,
                "supervisor": "supervisor",
            },
        )
        builder.add_edge(tool_node_name, agent_name)

    return builder

