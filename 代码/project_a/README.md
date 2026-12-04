# 项目 A：动量与质量因子原型

本目录使用当前沪深 300 成分股，构造 12-1 动量和 point-in-time ROE，
完成横截面标准化、Q1–Q5 分组、交易成本回测、因子有效性和稳健性检查。

## 数据依赖

输入来自 `代码/week04/data/`：

- `clean_financial.csv`
- `clean_valuation.csv`

历史行情由本项目单独下载到：

- `data/historical_daily.csv`

## 运行顺序

已有本地输入缓存时，可使用一条命令重建数据并验证结果：

```bash
python3 reproduce_results.py
```

从网络重新获取历史行情的完整顺序：

```bash
cd 代码/project_a

python3 fetch_historical_daily.py
python3 build_trade_calendar.py
python3 build_monthly_returns.py
python3 build_factor_panel.py
python3 build_roe_panel.py
python3 run_backtest.py
python3 calculate_factor_ic.py
python3 robustness_check.py
python3 plot_results.py
```

生成数据保存在 `data/`，属于可重复生成的本地文件，不提交 Git。

## 文件职责

| 文件 | 作用 |
| --- | --- |
| `config.py` | 统一输入、输出路径 |
| `data_loader.py` | 读取项目 A 的完整因子面板 |
| `fetch_historical_daily.py` | 下载项目 A 所需的长期历史日线 |
| `build_trade_calendar.py` | 生成月末信号日、建仓日和平仓日 |
| `build_monthly_returns.py` | 使用下一交易日开盘价计算持有期收益 |
| `build_factor_panel.py` | 计算 12-1 动量并合并未来收益 |
| `compare_momentum.py` | 比较 6-1 与 12-1 动量的覆盖和相关性 |
| `build_roe_panel.py` | 按可用日匹配 ROE，生成标准化得分和五分组 |
| `run_backtest.py` | 构造 Q5 等权组合，计算换手、交易成本和扣费后收益 |
| `reproduce_results.py` | 从本地输入重建 9 张派生 CSV，并校验前后哈希 |
| `plot_results.py` | 生成累计净值和分组收益图 |
| `calculate_factor_ic.py` | 计算月度 IC、Rank IC、ICIR 并保存汇总 |
| `robustness_check.py` | 比较三分组、五分组和剔除因子极值后的结果 |
| `factor_attribution.py` | 比较单动量、单 ROE 和综合得分 Q5 的收益来源 |

## 当前约束

- 只有当前沪深 300 名单，存在幸存者偏差。
- 历史行情覆盖 2023–2025 年，因子使用标准 12-1 动量。
- 正式收益区间为 2024-01 至 2025-08，共 20 个月，仍不能判断长期有效性。
- Q5 与等权基准均已计入单边 15 bps 交易成本。
- 动量仅有弱正向 IC，ROE 在样本内呈弱负相关，综合得分 IC 接近 0。
- 三组、五组和剔除因子极值后的方向一致，但 2024 年跑输、2025 年跑赢。
- 历史 PE/PB 和价值因子属于额外实验，不进入当前两因子 MVP。
- 单因子归因中，单动量 Q5 表现最强，单 ROE Q5 在样本内跑输基准。
