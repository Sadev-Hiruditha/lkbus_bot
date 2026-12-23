from datetime import datetime
from functools import lru_cache
import re
from langchain.agents import create_agent
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from sl_bus_bot.config import MODEL_NAME, SL_TZ
from sl_bus_bot.db import query_buses
from sl_bus_bot.prompts import SYSTEM_PROMPT


@tool
def search_bus_schedule(origin: str, destination: str, after_time: str = "00:00") -> str:
    """
    Search Sri Lankan bus schedules between two towns.
    Args:
        origin: Starting town in English (e.g., 'Kandy', 'Kurunegala').
        destination: Ending town in English (e.g., 'Kurunegala', 'Kandy').
        after_time: 24-hour time format 'HH:MM' (default '00:00').
    """
    if not re.match(r"^\d{2}:\d{2}$", after_time):
        after_time = "00:00"

    results = query_buses(origin, destination, after_time)
    if not results:
        return "NO_BUSES_FOUND"
    return str(results)


@lru_cache(maxsize=1)
def get_agent():
    return create_agent(
        model=MODEL_NAME,
        tools=[search_bus_schedule],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=InMemorySaver(),
    )


def ask_bus_bot(user_text: str, user_id: int) -> str:
    now_sl = datetime.now(SL_TZ).strftime("%H:%M")
    prompt = f"[Current SL Time: {now_sl}]\n<user_query>{user_text}</user_query>"
    result = get_agent().invoke(
        {"messages": [{"role": "user", "content": prompt}]},
        config={"configurable": {"thread_id": str(user_id)}},
    )
    content = result["messages"][-1].content
    if isinstance(content, list):
        return "".join(block.get("text", "") for block in content if isinstance(block, dict))
    return str(content)
