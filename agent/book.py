

from typing import TypedDict, List
from langchain_core.messages import BaseMessage, AIMessage
from langgraph.graph.state import RunnableConfig
from langgraph.config import get_store
from langchain.agents import create_agent
from langgraph.types import interrupt
from langgraph.graph import StateGraph, END
from llm import model

from memory import store, checkpointer

class UserInfo(TypedDict): 
    user_id: str
    hotel_name: str
    date: str
    num_guests: int

def book_hotel(user_info: UserInfo, config: RunnableConfig):
    """处理酒店预订并更新长期记忆"""
    user_id = config["configurable"].get("user_id")
    print(user_id)

    hotel_name = user_info.get("hotel_name")

    date = user_info.get("date")

    num_guests = user_info.get("num_guests")

    namespace = ("user_bookings",)

    # 存储用户个人预订历史
    user_bookings = store.get(namespace, user_id) or []
    user_bookings.append(user_info)
    store.put(namespace, user_id, user_bookings)

    # 更新总预订计数
    namespace = ("total_hotel_bookings",)
    total_bookings = store.get(namespace, 'total_bookings_num') or 0
    store.put(namespace, 'total_bookings_num', total_bookings + 1)

    return f"成功为用户 {user_id} 预订了 {hotel_name}，入住日期：{date}，入住人数：{num_guests}"

book_hotel_agent = create_agent(
    model=model,
    tools=[book_hotel],
    store=store,
    name="hotel_assistant",
    prompt="你是一个酒店预定助手。不需要用户ID、身份证号码、姓名和联系方式，就可以预定，请直接预定！"
)

def query_booking_from_store(config: RunnableConfig) -> str:
    """根据用户ID从存储中查询酒店预订信息。"""
    store = get_store()
    user_id = config["configurable"].get("user_id")
    booking_info = store.get(("user_bookings",), user_id)
 
    if booking_info and booking_info.value:
        return f"已找到预订信息：{str(booking_info.value)}"
    else:
        return "未找到该用户的预订信息"
    
class SubgraphState(TypedDict):
    messages: List[BaseMessage]

def authentication_and_query_node(state: SubgraphState, config: RunnableConfig):
    """
    这个节点首先中断图的执行以请求管理员ID，
    然后在恢复后验证ID，并调用工具查询信息。
    """
    # 核心：调用 interrupt() 来暂停图的执行
    admin_input = interrupt("请输入管理员id，如需退出查询，请输入exit")

        # 当图被恢复时，admin_input 将会获得传入的值
    if admin_input == "exit":
        result = "用户已退出查询。"
    elif admin_input == "admin_123":
        # 验证成功，调用真正的查询工具
        result = query_booking_from_store(config)
    else:
        # 验证失败
        result = f"没有权限查询：admin_id 不匹配 (输入为: '{admin_input}')"

    return {"messages": [AIMessage(content=result)]}

query_workflow = StateGraph(SubgraphState)
query_workflow.add_node("auth_and_query", authentication_and_query_node)
query_workflow.set_entry_point("auth_and_query")
query_workflow.add_edge("auth_and_query", END)

booking_query_subgraph = query_workflow.compile(checkpointer=checkpointer, store=store)

# 为子图命名，以便Supervisor可以调用它
booking_query_subgraph.name = "booking_info_assistant"

