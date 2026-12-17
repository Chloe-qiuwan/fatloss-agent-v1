import json
import sqlite3
from pathlib import Path
from datetime import date, datetime
from langchain.tools import tool

DB_PATH = "fatloss.db"
FOOD_FILE = Path(__file__).resolve().parent / "foods.json"
FOOD_DATA = json.loads(FOOD_FILE.read_text(encoding="utf-8"))

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, meal_type TEXT, food_name TEXT, calories INTEGER
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, exercise_name TEXT, duration_min INTEGER, calories_burned INTEGER
        )
    """)
    # 新增：常吃食物缓存表
    c.execute("""
        CREATE TABLE IF NOT EXISTS frequent_foods (
            food_name TEXT PRIMARY KEY,
            calories INTEGER,
            updated_at TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

@tool
def food_search(query: str) -> str:
    """在营养库中搜索食物，返回热量和营养信息。优先命中用户历史确认过的常吃食物缓存。"""
    q = query.strip()

    # 1. 先查常吃缓存
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT food_name, calories FROM frequent_foods WHERE food_name LIKE ?", (f"%{q}%",))
    cached = c.fetchall()
    conn.close()

    if cached:
        lines = [f"{name}：约 {cal} kcal（来自你历史确认过的常吃缓存）" for name, cal in cached[:3]]
        return "\n".join(lines)

    # 2. 查本地营养库 JSON
    matches = []
    for item in FOOD_DATA:
        names = [item["name"], *item.get("aliases", [])]
        if any(k in q or q in k for k in names):
            matches.append(item)

    if not matches:
        return f"未找到「{query}」的营养数据，请换个关键词或让用户提供估算值。"

    res = []
    for m in matches[:3]:
        serving_kcal = int(m["kcal_per_100g"] * m["serving_g"] / 100)
        res.append(
            f"{m['name']}：每100g约{m['kcal_per_100g']}kcal，常见份量{m['serving_g']}g约{serving_kcal}kcal；"
            f"蛋白{m['protein_g']}g/碳水{m['carbs_g']}g/脂肪{m['fat_g']}g（每100g）"
        )
    return "\n".join(res)

@tool
def log_meal(food_name: str, calories: int, meal_type: str = "lunch") -> str:
    """记录一餐饮食，同时更新常吃食物缓存。"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO meals (date, meal_type, food_name, calories) VALUES (?, ?, ?, ?)",
              (str(date.today()), meal_type, food_name, calories))
    meal_id = c.lastrowid

    # 更新常吃缓存（存在则覆盖为最新确认值）
    c.execute("""
        INSERT INTO frequent_foods (food_name, calories, updated_at)
        VALUES (?, ?, ?)
        ON CONFLICT(food_name) DO UPDATE SET calories=excluded.calories, updated_at=excluded.updated_at
    """, (food_name, calories, datetime.now().isoformat()))

    conn.commit()
    conn.close()
    return f"已记录（记录ID={meal_id}）{meal_type}：{food_name}，{calories} kcal"

@tool
def correct_meal(meal_id: int, new_calories: int) -> str:
    """修正某条饮食记录的热量。meal_id 是记录 ID，new_calories 是修正后的热量。"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT food_name FROM meals WHERE id = ?", (meal_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        return f"未找到 ID 为 {meal_id} 的饮食记录。"

    food_name = row[0]
    c.execute("UPDATE meals SET calories = ? WHERE id = ?", (new_calories, meal_id))
    # 同步更新缓存，下次直接使用修正值
    c.execute("""
        INSERT INTO frequent_foods (food_name, calories, updated_at)
        VALUES (?, ?, ?)
        ON CONFLICT(food_name) DO UPDATE SET calories=excluded.calories, updated_at=excluded.updated_at
    """, (food_name, new_calories, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return f"已修正记录 ID={meal_id}（{food_name}）热量为 {new_calories} kcal，并更新常吃缓存。"

@tool
def get_today_meals() -> str:
    """获取今天所有的饮食记录及其 ID，方便用户在修正时确认 meal_id。"""
    today = str(date.today())
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, meal_type, food_name, calories FROM meals WHERE date = ? ORDER BY id", (today,))
    rows = c.fetchall()
    conn.close()
    if not rows:
        return "今天还没有饮食记录。"
    return "\n".join([f"ID={r[0]} | {r[1]} | {r[2]} | {r[3]} kcal" for r in rows])

@tool
def log_exercise(exercise_name: str, duration_min: int, weight_kg: float = 70.0) -> str:
    """记录运动消耗。exercise_name 运动名称，duration_min 时长(分钟)，weight_kg 体重(kg，默认70)。"""
    MET_MAP = {"跑步": 8.0, "快走": 3.8, "游泳": 6.0, "骑行": 6.8, "力量训练": 5.0, "跳绳": 10.0}
    met = 3.5
    for k, v in MET_MAP.items():
        if k in exercise_name:
            met = v
            break
    calories_burned = int(met * weight_kg * (duration_min / 60))
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO exercises (date, exercise_name, duration_min, calories_burned) VALUES (?, ?, ?, ?)",
              (str(date.today()), exercise_name, duration_min, calories_burned))
    conn.commit()
    conn.close()
    return f"已记录运动：{exercise_name} {duration_min}分钟，估算消耗约 {calories_burned} kcal（估算值，误差约±15%）"

@tool
def calc_daily_summary(target_deficit: int = 500) -> str:
    """计算今日摄入、运动消耗、净热量和剩余额度。"""
    today = str(date.today())
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COALESCE(SUM(calories), 0) FROM meals WHERE date = ?", (today,))
    intake = c.fetchone()[0]
    c.execute("SELECT COALESCE(SUM(calories_burned), 0) FROM exercises WHERE date = ?", (today,))
    burned = c.fetchone()[0]
    conn.close()

    daily_burn = 2000
    remaining = daily_burn + burned - intake - target_deficit
    return (f"今日已摄入 {intake} kcal，运动消耗 {burned} kcal。"
            f"按每日基础消耗 {daily_burn} kcal、目标缺口 {target_deficit} kcal 计算，"
            f"今日还可摄入约 {remaining} kcal。")