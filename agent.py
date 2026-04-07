from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage

from tools import search_flights, search_hotels, calculate_budget
from dotenv import load_dotenv

load_dotenv()

# =========================
# 1. Đọc System Prompt
# =========================
with open("system_prompt.txt", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

# =========================
# 2. Khai báo State
# =========================
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

# =========================
# 3. Khởi tạo LLM và Tools
# =========================
tools_list = [search_flights, search_hotels, calculate_budget]

# llm = ChatOpenAI(model="gpt-4o-mini")  # sửa lại model đúng
llm = ChatAnthropic(
    model="claude-3-haiku-20240307",  # nhanh + rẻ
    temperature=0
)

llm_with_tools = llm.bind_tools(tools_list)

# =========================
# 4. Agent Node
# =========================
def agent_node(state: AgentState):
    messages = state["messages"]

    # thêm system prompt nếu chưa có
    if not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    response = llm_with_tools.invoke(messages)

    # ===== LOGGING =====
    if hasattr(response, "tool_calls") and response.tool_calls:
        for tc in response.tool_calls:
            print(f"Gọi tool: {tc['name']} | args: {tc['args']}")
    else:
        print("Trả lời trực tiếp")

    return {"messages": [response]}

# =========================
# 5. Xây dựng Graph
# =========================
builder = StateGraph(AgentState)

# nodes
builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(tools_list))

# flow
builder.add_edge(START, "agent")

builder.add_conditional_edges(
    "agent",
    tools_condition  # nếu có tool call → sang tools
)

builder.add_edge("tools", "agent")  # sau khi gọi tool → quay lại agent

# kết thúc nếu không gọi tool
builder.add_edge("agent", END)

graph = builder.compile()

# =========================
# 6. Chat loop
# =========================
if __name__ == "__main__":
    print("=" * 60)
    print("TravelBuddy - Trợ lý Du lịch Thông minh")
    print("Gõ 'quit' để thoát")
    print("=" * 60)

    while True:
        user_input = input("\nBạn: ").strip()

        if user_input.lower() in ("quit", "exit", "q"):
            break

        print("\nTravelBuddy đang suy nghĩ...")

        result = graph.invoke({
            "messages": [HumanMessage(content=user_input)]
        })

        final = result["messages"][-1]

        print(f"\nTravelBuddy: {final.content}")