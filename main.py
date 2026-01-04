from ast import mod
from langgraph_supervisor import create_supervisor
from agent.book import book_hotel_agent, booking_query_subgraph
from llm import model
from memory import store, checkpointer

workflow = create_supervisor(
    [book_hotel_agent, booking_query_subgraph],
    model=model,
    prompt=(
   "您是团队主管，负责管理酒店预订助手、以及用户信息查询助手。"
   "如需预定酒店，请交由 hotel_assistant 处理。"
   "如需查询用户的酒店预定信息，请交由 booking_info_assistant 处理。"
   "**注意**，你每次只能调用一个助理agent！"
    ),
)

supervisor = workflow.compile(checkpointer=checkpointer, store=store)