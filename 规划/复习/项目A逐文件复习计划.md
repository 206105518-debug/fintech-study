# 项目 A 逐文件复习计划

> 目标：能自己解释每个文件为什么存在、输入输出是什么、核心代码在做什么，
> 而不是只记住收益率和几个公式。

## 一、复习规则

每次复习只处理 1–2 个文件：

1. 先说明文件在整条链路中的位置。
2. 写出输入文件、输出文件和主键。
3. 逐段解释核心代码。
4. 找出潜在错误和边界条件。
5. 用户用自己的话复述。
6. 通过提问后，再进入下一个文件。

复习期间不改业务逻辑，不新增因子，不扩展研究范围。

## 二、文件顺序

### 阶段一：原始数据获取

1. `代码/week04/day19_akshare_intro.py`
   - 获取沪深300名单
   - 六位代码
   - 交易所判断
   - 保存 CSV
2. `代码/week04/day19_akshare_intro_answer.py`
   - 对比两个接口的列名差异
   - 失败降级
3. `代码/week04/day20_daily_hist.py`
   - 单只股票日线
   - 前复权
   - 重试
4. `代码/week04/day20_daily_hist_answer.py`
5. `代码/week04/day21_batch_fetch.py`
   - 批量循环
   - 限流
   - 异常隔离
   - 失败清单
6. `代码/week04/day22_valuation.py`
   - 最新市值、PE、PB

### 阶段二：数据清洗与管道

7. `代码/week04/day23_clean.py`
   - 字段类型
   - 主键
   - 重复和缺失
8. `代码/week04/fetchers.py`
   - 日线与财务公共取数
   - 可用日
9. `代码/week04/pipeline_config.py`
   - 路径、日期、主键、运行参数
10. `代码/week04/pipeline_state.py`
    - 日志、manifest、失败清单、日期覆盖
11. `代码/week04/pipeline_market.py`
    - 名单、估值、行业和财务读取
12. `代码/week04/pipeline_daily.py`
    - 日线增量更新与合并
13. `代码/week04/pipeline_transform.py`
    - 日期计算、清洗和合并
14. `代码/week04/pipeline_quality.py`
    - 质量报告
15. `代码/week04/pipeline_retry.py`
    - 失败股票重试
16. `代码/week04/pipeline.py`
    - 主流程、跳过、强制运行和失败分支

### 阶段三：项目 A 数据准备

17. `代码/project_a/config.py`
    - 路径和信号区间
18. `代码/project_a/fetch_historical_daily.py`
    - 长期历史日线
19. `代码/project_a/build_trade_calendar.py`
    - 信号日、建仓日、平仓日
20. `代码/project_a/build_monthly_returns.py`
    - 开盘价持有期收益

### 阶段四：因子构造

21. `代码/project_a/build_factor_panel.py`
    - 12-1 动量
22. `代码/project_a/build_roe_panel.py`
    - point-in-time ROE
    - 缩尾
    - z-score
    - 综合得分
    - 五分组
23. `代码/project_a/data_loader.py`
    - 公共读取函数

### 阶段五：回测与评价

24. `代码/project_a/run_backtest.py`
    - Q5 等权
    - 权重漂移
    - 换手
    - 成本
    - 基准
25. `代码/project_a/factor_attribution.py`
    - 单动量和单 ROE 归因
26. `代码/project_a/calculate_factor_ic.py`
    - IC、Rank IC、ICIR
27. `代码/project_a/robustness_check.py`
    - 三组、五组、剔除极值、年度汇总
28. `代码/project_a/plot_results.py`
    - 累计净值和分组图
29. `代码/project_a/reproduce_results.py`
    - 一键复现和哈希校验

### 阶段六：额外实验，不作为正式模型

30. `代码/project_a/fetch_historical_valuation.py`
31. `代码/project_a/probe_valuation_history.py`
32. `代码/project_a/probe_valuation_panel.py`
33. `代码/project_a/build_value_panel.py`

这些文件只用于价值因子探索，复习时要明确它们不进入正式两因子模型。

## 三、每个文件的验收问题

- 这个文件为什么需要存在？
- 输入是什么？来自哪个文件或接口？
- 输出是什么？主键是什么？
- 核心函数有哪些？
- 哪个步骤最容易产生前视偏差？
- 哪些异常被捕获，哪些没有被处理？
- 如果数据源字段变化，哪一行最先报错？
- 这个文件如何影响最终 Q5 收益？

## 四、进度记录

| 日期 | 文件 | 状态 | 用户复述或检查结果 |
| --- | --- | --- | --- |
| 2026-12-13 | `day19_akshare_intro.py` | ✅ | 验证 300 行 × 3 列、代码为字符串、主键无重复且无缺失；理解名单是股票池入口 |
| 2026-12-14 | `day20_daily_hist.py` | ✅ | 能解释前复权、sh/sz 请求前缀、股票代码列、日期排序、空表检查和 reset_index |
| 2026-12-14 | `day20_daily_hist_answer.py` | ✅ | 已比较新浪与东财接口的代码格式、列名和成交量单位差异 |
| 2026-12-14 | `day21_batch_fetch.py` | ✅ | 能说明单股失败不能阻断批量、None 与异常的处理方式、以及股票代码加日期主键去重 |
| 2026-12-15 | `day22_valuation.py` | ✅ | 能说明左连接保留名单、负 PE 的亏损含义，以及字段级异常隔离 |
| 2026-12-16 | `day23_clean.py` | 🟡 | 正在复习字段类型、主键、重复、缺失与质量报告 |
