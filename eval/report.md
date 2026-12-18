# Agent 评测报告

- 总用例数: 20
- 通过率: 20/20 (100.0%)
- 工具调用命中率: 100.0%
- 平均响应耗时: 1.57s

| ID | 输入 | 期望工具 | 实际调用 | 工具命中 | 热量OK | 耗时(s) |
|---|---|---|---|---|---|---|
| 1 | 牛肉面热量多少 | food_search | food_search | ✅ | ✅ | 1.61 |
| 2 | 鸡胸肉每100g多少热量 | food_search | food_search | ✅ | ✅ | 1.02 |
| 3 | 卤蛋一个大概多少卡 | food_search | food_search | ✅ | ✅ | 1.36 |
| 4 | 中午吃了碗牛肉面，帮我记到午餐 | food_search,log_meal | food_search,log_meal | ✅ | ✅ | 1.6 |
| 5 | 早上吃了两个卤蛋一杯牛奶，记一下早餐 | food_search,log_meal | food_search,food_search,log_meal,log_meal | ✅ | ✅ | 1.93 |
| 6 | 晚餐吃了150g鸡胸肉和一碗白米饭，记下来 | food_search,log_meal | food_search,food_search,log_meal,log_meal | ✅ | ✅ | 2.33 |
| 7 | 跑步30分钟消耗多少 | log_exercise | log_exercise | ✅ | ✅ | 1.23 |
| 8 | 快走40分钟，帮我记一下运动 | log_exercise | log_exercise | ✅ | ✅ | 0.93 |
| 9 | 今天吃了什么，还能吃多少 | calc_daily_summary | calc_daily_summary | ✅ | ✅ | 1.79 |
| 10 | 中午吃了150g三文鱼，记午餐 | food_search,log_meal | food_search,log_meal | ✅ | ✅ | 1.57 |
| 11 | 一根香蕉的热量 | food_search | food_search | ✅ | ✅ | 1.63 |
| 12 | 喝了300ml无糖豆浆,帮我记一下 | food_search,log_meal | food_search,log_meal | ✅ | ✅ | 1.9 |
| 13 | 吃了一块牛油果，100g左右 | food_search | food_search | ✅ | ✅ | 1.17 |
| 14 | 游泳1小时，帮我记录 | log_exercise | log_exercise | ✅ | ✅ | 1.1 |
| 15 | 晚上吃了200g豆腐和一份菠菜,帮我记下来 | food_search,log_meal | food_search,food_search,log_meal,log_meal | ✅ | ✅ | 2.49 |
| 16 | 喝了一杯奶茶 | food_search | food_search,food_search | ✅ | ✅ | 2.25 |
| 17 | 今天吃了一顿火锅，帮我记下来 | food_search | food_search | ✅ | ✅ | 1.66 |
| 18 | 吃了一粒空气，热量多少 |  |  | ✅ | ✅ | 0.79 |
| 19 | 记录一下体重70kg，跑步半小时 | log_exercise | log_exercise | ✅ | ✅ | 1.15 |
| 20 | 帮我看看今天总摄入和运动消耗 | calc_daily_summary | calc_daily_summary | ✅ | ✅ | 1.86 |