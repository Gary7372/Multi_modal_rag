from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableLambda
from typing import TypedDict, List
from langchain_core.documents import Document

# Import our custom modules
from retriever import get_retriever
from table_interpreter import run_table_interpreter_agent
from generator import generate_answer


def build_graph():
    # Define State
    class GraphState(TypedDict):
        query: str
        documents: List[Document]
        answer: str

    # Node 1: Retrieve
    def retrieve_node(state: GraphState) -> GraphState:
        print("---RETRIEVING---")
        retriever_func = get_retriever()
        docs = retriever_func.invoke(state["query"])
        return {"documents": docs}

    # Node 2: Process Tables Only
    # (Graphs are already interpreted, so they pass through this node untouched)
    def table_agent_node(state: GraphState) -> GraphState:
        print("---CHECKING FOR TABLES---")
        raw_docs = state["documents"]
        processed_docs = run_table_interpreter_agent(raw_docs)
        return {"documents": processed_docs}

    # Node 3: Generate
    def generate_node(state: GraphState) -> GraphState:
        print("---GENERATING---")
        answer, _ = generate_answer(state["query"], state["documents"])
        return {"answer": answer}

    # Build Graph
    graph = StateGraph(GraphState)

    graph.add_node("retriever", RunnableLambda(retrieve_node))
    graph.add_node("table_interpreter", RunnableLambda(table_agent_node))
    graph.add_node("generator", RunnableLambda(generate_node))

    # Define Flow
    graph.set_entry_point("retriever")
    graph.add_edge("retriever", "table_interpreter")
    graph.add_edge("table_interpreter", "generator")
    graph.add_edge("generator", END)

    return graph.compile()