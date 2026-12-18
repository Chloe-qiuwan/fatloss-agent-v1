# 🥗 减脂期饮食与运动管理 AI Agent

一个基于 **LangChain v1 (`create_agent`) + DeepSeek + SQLite + Streamlit** 的智能体应用。  
用户通过自然语言记录饮食与运动，Agent 自动完成食物营养检索、热量估算、持久化记录、运动消耗计算、日额度汇总，并支持记录修正与常吃食物缓存。

## ✨ 核心特性

- **自然语言录入**：一句话拆解多个食物与餐次，替代传统 App 的手动查库录入
- **工具调用编排**：6 个业务工具，由 Agent 根据上下文自动决定调用顺序
- **防幻觉与澄清机制**：未收录食物（如奶茶、火锅）主动追问规格或给估算区间，不假装精确
- **估算-确认-修正闭环**：支持按记录 ID 修正热量，修正值自动反哺常吃缓存
- **持久化存储**：SQLite 存储饮食/运动记录与常吃食物缓存，重启不丢
- **Web 交互界面**：Streamlit 对话页 + 侧边栏实时今日汇总
- **可量化评测**：20 条评测集覆盖正常/模糊/幻觉诱导场景，自动生成报告
- **用户画像与动态 TDEE**：支持设置身高/体重/年龄/性别/活动系数/目标缺口，基于 Mifflin-St Jeor 公式动态计算 BMR 与 TDEE，运动消耗默认使用画像体重
- **FastAPI 服务化**：将 Agent 封装为 `/chat` 和 `/health` 接口，返回回复文本、工具调用列表与耗时统计，方便前端或小程序接入

## 🏗️ 架构

```mermaid
flowchart LR
    U[用户/前端] --> FE[Streamlit UI]
    FE --> AG[LangChain create_agent]
    FE -.可选.-> API[FastAPI /chat]
    API --> AG
    AG --> LLM[DeepSeek Chat]
    AG --> T1[food_search]
    AG --> T2[log_meal]
    AG --> T3[correct_meal]
    AG --> T4[get_today_meals]
    AG --> T5[log_exercise]
    AG --> T6[calc_daily_summary]
    AG --> T7[set_user_profile]
    AG --> T8[get_user_profile]
    T1 --> JSON[foods.json 只读营养库]
    T1 --> CACHE[(frequent_foods 缓存)]
    T2 --> DB[(fatloss.db SQLite)]
    T3 --> DB
    T4 --> DB
    T5 --> DB
    T6 --> DB
    T7 --> DB
    T8 --> DB
```

## 🛠️ 技术栈

- **Agent 编排**：LangChain v1 `create_agent`（底层 LangGraph 状态机，未显式引入 LangGraph）
- **模型**：DeepSeek Chat（OpenAI 兼容接口，`temperature=0` 提升工具调用稳定性）
- **数据层**：`foods.json` 只读营养库（30 条常见食物）+ SQLite（`meals` / `exercises` / `frequent_foods`）
- **前端**：Streamlit
- **配置管理**：`python-dotenv` 读取 `.env`

## 🔧 工具列表

| 工具 | 作用 |
|---|---|
| `food_search` | 优先查常吃缓存，再查营养库，支持别名匹配 |
| `log_meal` | 写入饮食记录并更新常吃缓存 |
| `correct_meal` | 按记录 ID 修正热量，同步更新缓存 |
| `get_today_meals` | 查询今日记录及 ID，便于修正 |
| `log_exercise` | 基于 MET 值估算运动消耗并写入 |
| `calc_daily_summary` | 汇总今日摄入、运动消耗与剩余额度 |
| `set_user_profile` | 更新用户画像（体重/身高/年龄/性别/活动系数/目标缺口） |
| `get_user_profile` | 查询画像并基于 Mifflin-St Jeor 计算 BMR/TDEE |

## 📊 评测结果

在 20 条评测集（覆盖单食物、多食物、运动、汇总、未收录食物、幻觉诱导）上运行 `eval/run_eval.py`：

| 指标 | 初版 | 调优后 |
|---|---|---|
| 通过率 | 17/20 (85.0%) | **20/20 (100.0%)** |
| 工具调用命中率 | 90.0% | **100.0%** |
| 平均耗时 | 1.44s | **1.57s** |

### 调优过程（工程复盘）

1. **初版暴露问题**：部分热量区间预期过窄（如三文鱼 150g 实际约 312 kcal），以及未显式要求记录时 Agent 只查不记（符合安全边界）。
2. **工具调用随机性**：同一输入（如“记录体重70kg，跑步半小时”）出现有时调 `log_exercise`、有时不调的情况。
3. **修复手段**：
    - 对齐评测用例与产品策略（明确说“记一下”才写入）
    - `temperature=0` 降低随机性
    - 强化 `system_prompt` 工具调用规则，禁止“假装调用工具”
4. **结果**：通过率与工具命中率均提升至 100%。

## 🚀 本地运行

```bash
# 1. 创建并激活虚拟环境
python -m venv .venv
.venv\Scripts\activate  # Windows PowerShell

# 2. 安装依赖
pip install langchain langchain-openai langchain-deepseek python-dotenv streamlit

# 3. 配置 .env
OPENAI_API_KEY=sk-你的key
OPENAI_BASE_URL=https://api.deepseek.com

# 4. 命令行对话
python main.py

# 5. Web 界面
streamlit run app.py

# 6. 运行评测
python eval/run_eval.py

# 7. 启动 FastAPI 服务
uvicorn api:app --reload --port 8000
# 接口测试：POST http://127.0.0.1:8000/chat
```

## 📁 项目结构

```
fatloss-agent/
├── .env                  # API Key（不上传 Git）
├── .gitignore
├── foods.json            # 只读营养库（30 条常见食物）
├── tools.py              # 6 个 Agent 工具 + SQLite 初始化
├── agent.py              # LangChain create_agent 组装
├── main.py               # 命令行多轮对话入口
├── app.py                # Streamlit Web 界面
├── fatloss.db            # SQLite 数据（不上传 Git）
├── api.py                # FastAPI 服务化接口
└── eval/
    ├── cases.jsonl       # 20 条评测用例
    ├── run_eval.py       # 自动评测脚本
    └── report.md         # 评测报告
```

## 🔮 后续优化方向

- 接入真实营养库（USDA FoodData Central / 国内食物成分表）与图片识别录入
- 接入 Apple Health / 华为运动健康真实运动数据
- 将 SQLite 升级为 PostgreSQL，支持多用户
- 增加用户画像（身高、体重、TDEE、忌口）与个性化目标动态计算