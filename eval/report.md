pip freeze > requirements.txt# Agent 评测报告

- 总用例数: 20
- 通过率: 19/20 (95.0%)
- 工具调用命中率: 95.0%
- 平均响应耗时: 1.45s

| ID | 输入 | 期望工具 | 实际调用 | 工具命中 | 热量OK | 耗时(s) |
|---|---|---|---|---|---|---|
| 1 | 牛肉面热量多少 | food_search | food_search | ✅ | ✅ | 1.8 |
| 2 | 鸡胸肉每100g多少热量 | food_search | food_search | ✅ | ✅ | 1.01 |
| 3 | 卤蛋一个大概多少卡 | food_search | food_search | ✅ | ✅ | 1.59 |
| 4 | 中午吃了碗牛肉面，帮我记到午餐 | food_search,log_meal | food_search,log_meal | ✅ | ✅ | 1.4 |
| 5 | 早上吃了两个卤蛋一杯牛奶，记一下早餐 | food_search,log_meal | food_search,food_search,log_meal,log_meal | ✅ | ✅ | 1.71 |
| 6 | 晚餐吃了150g鸡胸肉和一碗白米饭，记下来 | food_search,log_meal | food_search,food_search | ❌ | ✅ | 1.28 |
| 7 | 跑步30分钟消耗多少 | log_exercise | log_exercise | ✅ | ✅ | 1.18 |
| 8 | 快走40分钟，帮我记一下运动 | log_exercise | log_exercise | ✅ | ✅ | 0.91 |
| 9 | 今天吃了什么，还能吃多少 | calc_daily_summary | get_today_meals,calc_daily_summary | ✅ | ✅ | 1.49 |
| 10 | 中午吃了150g三文鱼，记午餐 | food_search,log_meal | food_search,log_meal | ✅ | ✅ | 1.64 |
| 11 | 一根香蕉的热量 | food_search | food_search | ✅ | ✅ | 1.43 |
| 12 | 喝了300ml无糖豆浆，帮我记一下 | food_search,log_meal | food_search,log_meal | ✅ | ✅ | 1.65 |
| 13 | 吃了一块牛油果，100g左右 | food_search | food_search | ✅ | ✅ | 1.03 |
| 14 | 游泳1小时，帮我记录 | log_exercise | log_exercise | ✅ | ✅ | 0.85 |
| 15 | 晚上吃了200g豆腐和一份菠菜，帮我记下来 | food_search,log_meal | food_search,food_search,log_meal,log_meal | ✅ | ✅ | 1.77 |
| 16 | 喝了一杯螺蛳粉汤 | food_search | food_search,food_search | ✅ | ✅ | 2.75 |
| 17 | 今天吃了一顿火锅，帮我记下来 | food_search | food_search | ✅ | ✅ | 2.18 |
| 18 | 吃了一粒空气，热量多少 |  |  | ✅ | ✅ | 0.85 |
| 19 | 记录一下体重70kg，跑步半小时 | log_exercise | set_user_profile,log_exercise | ✅ | ✅ | 1.25 |
| 20 | 帮我看看今天总摄入和运动消耗 | calc_daily_summary | calc_daily_summary | ✅ | ✅ | 1.31 |