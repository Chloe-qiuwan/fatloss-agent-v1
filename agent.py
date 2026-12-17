import os
from pathlib import Path
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from tools import (
    food_search, log_meal, correct_meal, get_today_meals,
    log_exercise, calc_daily_summary
)

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

llm = ChatOpenAI(
    model="deepseek-chat",
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
    temperature=0,
)

agent = create_agent(
    model=llm,
    tools=[food_search, log_meal, correct_meal, get_today_meals, log_exercise, calc_daily_summary],
    system_prompt="""你是一个减脂期饮食与运动管理助手。

严格遵守以下规则：
1. 用户问食物热量 → 必须调用 food_search。
2. 用户明确说“记/记录/帮我记”进食 → 先 food_search，再 log_meal。
3. 用户陈述吃了什么但没要求记录 → 查热量并询问是否记录，不要擅自写入。
4. 用户说“记错了/改成/热量不对/修正某条记录” → 先调用 get_today_meals 找 ID，再调用 correct_meal。
5. 用户提到运动+时长 → 调用 log_exercise。
6. 用户问今天摄入/消耗/还能吃多少 → 调用 calc_daily_summary。
7. 查不到营养数据不要编造精确数字，说明未收录并请用户补充规格或给估算区间。
8. 估算热量/运动消耗必须说明是估算值。"""
)