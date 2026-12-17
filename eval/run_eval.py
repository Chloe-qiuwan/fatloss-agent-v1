import json
import re
import sys
import time
from pathlib import Path

# 把项目根目录加入 sys.path，确保能 import agent
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent import agent

CASES_FILE = Path(__file__).resolve().parent / "cases.jsonl"
REPORT_FILE = Path(__file__).resolve().parent / "report.md"

def extract_tools(messages):
    """从 LangChain 返回的消息列表中提取本轮调用过的工具名"""
    called = []
    for msg in messages:
        # AIMessage 里如果包含 tool_calls
        tool_calls = getattr(msg, "tool_calls", None)
        if tool_calls:
            for tc in tool_calls:
                name = tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", None)
                if name:
                    called.append(name)
    return called

def extract_kcals(text):
    """从回复文本中提取数字（粗提取，用于和预期区间做粗略比对）"""
    nums = re.findall(r"\d+(?:\.\d+)?", text.replace(",", ""))
    return [float(n) for n in nums]

def in_any_range(nums, lo, hi):
    return any(lo <= n <= hi for n in nums)

def main():
    cases = [json.loads(line) for line in CASES_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]
    results = []
    total_time = 0.0

    for c in cases:
        print(f"\n[Case {c['id']}] {c['input']}")
        t0 = time.time()
        try:
            res = agent.invoke({"messages": [{"role": "user", "content": c["input"]}]})
            cost = time.time() - t0
            total_time += cost

            msgs = res["messages"]
            called = extract_tools(msgs)
            answer = msgs[-1].content if msgs else ""

            # 工具命中检查：expect_tools 全部实际被调用（允许额外调用）
            expected = c.get("expect_tools", [])
            tool_hit = all(t in called for t in expected)

            # 热量区间检查
            kcal_ok = True
            if c.get("kcal_range"):
                lo, hi = c["kcal_range"]
                nums = extract_kcals(answer)
                kcal_ok = in_any_range(nums, lo, hi)

            status = "PASS" if (tool_hit and kcal_ok) else "FAIL"
            print(f"  调用工具: {called} | 期望: {expected} | 工具命中: {tool_hit} | 热量区间OK: {kcal_ok} | {cost:.2f}s | {status}")
            results.append({
                "id": c["id"], "input": c["input"], "called": called, "expected": expected,
                "tool_hit": tool_hit, "kcal_ok": kcal_ok, "cost": round(cost, 2),
                "answer_snippet": answer[:180].replace("\n", " ")
            })
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append({"id": c["id"], "input": c["input"], "error": str(e)})

    # 统计
    n = len(results)
    passed = sum(1 for r in results if r.get("tool_hit") and r.get("kcal_ok"))
    tool_rate = sum(1 for r in results if r.get("tool_hit")) / n * 100 if n else 0
    kcal_cases = [r for r in results if r.get("kcal_ok") is not None and r.get("kcal_ok")]
    kcal_total = sum(1 for r in results if "kcal_ok" in r and r.get("kcal_ok") is not None)

    print("\n" + "=" * 50)
    print(f"总用例: {n} | 通过: {passed} | 通过率: {passed/n*100:.1f}%")
    print(f"工具调用命中率: {tool_rate:.1f}%")
    print(f"平均耗时: {total_time/n:.2f}s")
    print("=" * 50)

    # 生成 Markdown 报告
    lines = [
        "# Agent 评测报告",
        "",
        f"- 总用例数: {n}",
        f"- 通过率: {passed}/{n} ({passed/n*100:.1f}%)",
        f"- 工具调用命中率: {tool_rate:.1f}%",
        f"- 平均响应耗时: {total_time/n:.2f}s",
        "",
        "| ID | 输入 | 期望工具 | 实际调用 | 工具命中 | 热量OK | 耗时(s) |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        if "error" in r:
            lines.append(f"| {r['id']} | {r['input']} | - | ERROR: {r['error']} | - | - | - |")
        else:
            lines.append(
                f"| {r['id']} | {r['input']} | {','.join(r['expected'])} | {','.join(r['called'])} "
                f"| {'✅' if r['tool_hit'] else '❌'} | {'✅' if r['kcal_ok'] else '❌'} | {r['cost']} |"
            )
    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n报告已写入: {REPORT_FILE}")

if __name__ == "__main__":
    main()