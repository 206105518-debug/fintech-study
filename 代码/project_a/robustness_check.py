"""检查分组数量和极端值处理对项目 A 结果的影响。"""

import pandas as pd

from config import OUTPUT_DIR

from run_backtest import run_backtest

from build_roe_panel import assign_quintiles

from data_loader import load_factor_panel


def assign_three_groups(series):
    """按综合得分从低到高分成三组。"""
    return pd.qcut(
        series.rank(method="first"),
        q=3,
        labels=["G1", "G2", "G3"],
    )


def build_group_weights(panel, group_col, top_group):
    """给指定最高分组分配每月等权目标权重。"""
    weights=panel[
        panel[group_col]==top_group
    ][
        ["month","股票代码","future_return"]
    ].copy()

    weights["target_weight"]=(
        1
        /weights.groupby("month")["股票代码"].transform("count")
    )

    assert not weights.duplicated(
        ["month","股票代码"]
    ).any()
    assert (
        weights.groupby("month")["target_weight"]
        .sum()
        .round(10)
        .eq(1)
        .all()
    )
    return weights


def calculate_group_returns(panel, group_col):
    """计算指定分组列的平均月度收益。"""
    return (
        panel.groupby(
            ["month", group_col],
            observed=True,
        )["future_return"]
        .mean()
        .unstack()
    )


def remove_score_extremes(panel):
    """每月剔除综合得分上下各 1% 的股票。"""
    frames = []

    for _, group in panel.groupby("month", sort=True):
        lower = group["score"].quantile(0.01)
        upper = group["score"].quantile(0.99)
        kept = group[
            group["score"].between(lower, upper)
        ]
        frames.append(kept)

    return pd.concat(frames, ignore_index=True)


def summarize_returns_by_period(comparison):
    """汇总 2024、2025 和全样本的扣费后累计收益。"""
    data = comparison.copy()
    if "month" not in data.columns:
        data = data.reset_index()

    data["year"] = data["month"].str.slice(0, 4)

    periods = [
        ("2024", data[data["year"] == "2024"]),
        ("2025", data[data["year"] == "2025"]),
        ("2024-2025", data),
    ]

    records = []
    for period, group in periods:
        record = {"period": period}

        for column in [
            "Q5_net",
            "G3_net",
            "trim_net",
            "benchmark_net",
        ]:
            record[column] = (1 + group[column]).prod() - 1

        record["Q5_diff"] = (
            record["Q5_net"] - record["benchmark_net"]
        )
        record["G3_diff"] = (
            record["G3_net"] - record["benchmark_net"]
        )
        record["trim_diff"] = (
            record["trim_net"] - record["benchmark_net"]
        )
        records.append(record)

    return pd.DataFrame(records)


def main():
    """生成三分组并打印平均月度收益。"""
    panel = load_factor_panel()
    panel["group_3"] = panel.groupby("month")["score"].transform(
        assign_three_groups
    )

    group_returns = calculate_group_returns(
        panel,
        "group_3",
    )

    print("三分组记录数：")
    print(panel.groupby("group_3", observed=True).size().to_string())

    print("\n三分组平均月度收益（%）：")
    print((group_returns.mean() * 100).round(2).to_string())

    print("\n最高组 G3 每月股票数：")
    print(
        panel[panel["group_3"] == "G3"]
        .groupby("month")
        .size()
        .to_string()
    )

    g3_weights = build_group_weights(
        panel,
        group_col="group_3",
        top_group="G3",
    )
    g3_results = run_backtest(g3_weights).set_index("month")

    base_results = pd.read_csv(
        OUTPUT_DIR / "backtest_results.csv",
        index_col="month",
    )

    comparison = pd.DataFrame({
        "Q5_net": base_results["net_return"],
        "G3_net": g3_results["net_return"],
        "benchmark_net": base_results["benchmark_net_return"],
    })
    comparison["G3_excess_net"] = (
        comparison["G3_net"]
        - comparison["benchmark_net"]
    )

    print("\n5组 Q5 与 3组 G3 扣费后比较（%）：")
    print(
        comparison[["Q5_net","G3_net","benchmark_net","G3_excess_net"]]
        .mul(100).round(4).to_string()
    )

    print("\n累计净收益（%）：")
    print("5组 Q5：", ((1 + comparison["Q5_net"]).prod() - 1) * 100)
    print("3组 G3：", ((1 + comparison["G3_net"]).prod() - 1) * 100)
    print("等权基准：", ((1 + comparison["benchmark_net"]).prod() - 1) * 100)

    print("\nG3 平均换手率：", f"{g3_results['turnover'].mean():.2%}")
    print(
        "G3 扣费后跑赢基准月份：",
        int((comparison["G3_excess_net"] > 0).sum()),
        "/",
        len(comparison),
    )

    trimmed = remove_score_extremes(panel)
    trimmed["group_trim"] = (
        trimmed.groupby("month")["score"]
        .transform(assign_quintiles)
    )

    trimmed_returns = calculate_group_returns(
        trimmed,
        "group_trim",
    )

    print("\n剔除 score 上下 1% 后的分组均值（%）：")
    print(
        (trimmed_returns.mean() * 100)
        .round(2)
        .to_string()
    )

    print("\n剔除后 Q5 每月股票数：")
    print(
        trimmed[trimmed["group_trim"] == "Q5"]
        .groupby("month")
        .size()
        .to_string()
    )

    trim_weights = build_group_weights(
        trimmed,
        group_col="group_trim",
        top_group="Q5",
    )
    trim_results = run_backtest(trim_weights).set_index("month")

    comparison["trim_net"] = trim_results["net_return"]
    comparison["trim_excess_net"] = (
        comparison["trim_net"]
        - comparison["benchmark_net"]
    )
    print("\n原 Q5、三组 G3、剔除极端值 Q5（%）：")
    print(
        comparison[
            [
                "Q5_net",
                "G3_net",
                "trim_net",
                "benchmark_net",
                "trim_excess_net"
                ]
            ]
        .mul(100).round(4).to_string()
    )

    print("\n累计净收益（%）：")
    print(
        "原 Q5：",
        f"{((1 + comparison['Q5_net']).prod() - 1) * 100:.2f}",
    )
    print(
        "三组 G3：",
        f"{((1 + comparison['G3_net']).prod() - 1) * 100:.2f}",
    )
    print(
        "剔除极端值 Q5：",
        f"{((1 + comparison['trim_net']).prod() - 1) * 100:.2f}",
    )
    print(
        "等权基准：",
        f"{((1 + comparison['benchmark_net']).prod() - 1) * 100:.2f}",
    )

    print(
        "\n剔除极端值 Q5 平均换手率：",
        f"{trim_results['turnover'].mean():.2%}",
    )
    print(
        "剔除极端值 Q5 跑赢基准月份：",
        int((comparison["trim_excess_net"] > 0).sum()),
        "/",
        len(comparison),
    )

    comparison_path = OUTPUT_DIR / "robustness_comparison.csv"
    comparison.reset_index().to_csv(
        comparison_path,
        index=False,
        encoding="utf-8-sig",
    )
    print("\n稳健性逐月比较已保存：", comparison_path)

    annual_summary = summarize_returns_by_period(comparison)
    annual_path = OUTPUT_DIR / "robustness_annual_returns.csv"
    annual_summary.to_csv(
        annual_path,
        index=False,
        encoding="utf-8-sig",
    )

    print("\n稳健性年度汇总（%）：")
    print(
        (annual_summary.set_index("period") * 100)
        .round(2)
        .to_string()
    )
    print("稳健性年度汇总已保存：", annual_path)


if __name__ == "__main__":
    main()
