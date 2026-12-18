import sqlite3
from datetime import date
import streamlit as st
from agent import agent
from tools import get_profile_row
from vision import image_to_food_text

DB_PATH = "fatloss.db"

st.set_page_config(page_title="减脂饮食 Agent", page_icon="🥗", layout="centered")
st.title("🥗 减脂期饮食与运动管理 Agent")
st.caption("自然语言记录饮食与运动，Agent 自动查热量、算缺口、支持修正与缓存。")

# ---------- 侧边栏：今日汇总 ----------
with st.sidebar:
    st.header("📊 今日汇总")
    today = str(date.today())
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COALESCE(SUM(calories), 0) FROM meals WHERE date = ?", (today,))
    intake = c.fetchone()[0]
    c.execute("SELECT COALESCE(SUM(calories_burned), 0) FROM exercises WHERE date = ?", (today,))
    burned = c.fetchone()[0]
    c.execute("SELECT id, meal_type, food_name, calories FROM meals WHERE date = ? ORDER BY id", (today,))
    meals = c.fetchall()
    conn.close()

    # 在侧边栏读取用户画像计算 TDEE

    weight, height, age, gender, activity, target_deficit = get_profile_row()
    if gender == "male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    daily_burn = int(bmr * activity)
    remaining = daily_burn + burned - intake - target_deficit

    st.metric("已摄入 (kcal)", intake)
    st.metric("运动消耗 (kcal)", burned)
    st.metric("还可摄入", f"{remaining} kcal")
    st.progress(min(intake / max(daily_burn + burned, 1), 1.0), text=f"摄入进度 {intake}/{daily_burn + burned}")

    st.subheader("今日记录")
    if meals:
        for m_id, m_type, m_food, m_kcal in meals:
            st.write(f"`ID={m_id}` {m_type} · {m_food} · {m_kcal} kcal")
    else:
        st.write("暂无记录")

    if st.button("🔄 刷新汇总"):
        st.rerun()

# ---------- 聊天历史 ----------
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

uploaded_file = st.file_uploader("📷 上传食物图片（可选，自动识别后记录）", type=["jpg", "jpeg", "png"])
if uploaded_file:
    if st.button("识别图片并记录"):
        with st.spinner("正在识别图片中的食物..."):
            image_bytes = uploaded_file.read()
            food_text = image_to_food_text(image_bytes, uploaded_file.type)

        prompt_text = f"我发了一张食物照片，识别结果是：{food_text}。请帮我查热量并记录。"
        st.session_state.messages.append({"role": "user", "content": prompt_text})

        with st.chat_message("user"):
            st.markdown(f"📷 上传了食物图片，识别为：**{food_text}**")
            st.image(image_bytes, width=260)

        with st.chat_message("assistant"):
            with st.spinner("Agent 正在查热量并记录..."):
                lc_messages = [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages
                    if m["role"] in ("user", "assistant")
                ]
                result = agent.invoke({"messages": lc_messages})
                reply = result["messages"][-1].content
                st.markdown(reply)

        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()

# ---------- 输入框 ----------
if prompt := st.chat_input("例如：中午吃了碗牛肉面，帮我记午餐"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Agent 正在查热量并记录..."):
            lc_messages = [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages
                if m["role"] in ("user", "assistant")
            ]
            result = agent.invoke({"messages": lc_messages})
            reply = result["messages"][-1].content

            # 提取工具调用记录
            called_tools = []
            for m in result["messages"]:
                tool_calls = getattr(m, "tool_calls", None)
                if tool_calls:
                    for tc in tool_calls:
                        name = tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", None)
                        if name:
                            called_tools.append(name)

            st.markdown(reply)
            if called_tools:
                st.caption(f"🔧 本轮调用工具：{', '.join(called_tools)}")

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()