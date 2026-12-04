"""比较动量、ROE 和综合得分的 Q5 组合收益。"""

import pandas as pd

from build_roe_panel import assign_quintiles
from config import OUTPUT_DIR
from data_loader import load_factor_panel
from robustness_check import build_group_weights
from run_backtest import run_backtest

FACTORS = {
    "momentum": "momentum_z",
    "roe": "ROE_z",
    "combined": "score",
}


def run_factor_portfolio(panel, factor_col, label):
    """用单一因子排序构造 Q5 组合并返回逐月回测。"""
    data=panel.copy()
    group_col=f"group_{label}"

    data[group_col]=data.groupby("month")[factor_col].transform(assign_quintiles)
    weights=build_group_weights(
        data,
        group_col=group_col,
        top_group="Q5",
    )
    return run_backtest(weights).set_index("month")


def summarize_attribution(results, base_results):
    """按年度和全样本汇总三种 Q5 的净收益表现。"""
    periods = [
        ("2024", "2024"),
        ("2025", "2025"),
        ("2024-2025", None),
    ]
    rows = []

    for label, result in results.items():
        for period_name, year_prefix in periods:
            if year_prefix is None:
                result_subset = result
                base_subset = base_results
            else:
                mask = result.index.str.startswith(year_prefix)
                result_subset = result.loc[mask]
                base_subset = base_results.loc[mask]

            gross_return = (
                (1 + result_subset["gross_return"]).prod() - 1
            )
            net_return = (
                (1 + result_subset["net_return"]).prod() - 1
            )
            benchmark_net = (
                (1 + base_subset["benchmark_net_return"]).prod() - 1
            )

            rows.append({
                "strategy": label,
                "period": period_name,
                "gross_return": gross_return,
                "net_return": net_return,
                "benchmark_net_return": benchmark_net,
                "excess_net": net_return - benchmark_net,
                "avg_turnover": result_subset["turnover"].mean(),
                "win_rate": (
                    result_subset["net_return"]
                    > base_subset["benchmark_net_return"]
                ).mean(),
            })

    return pd.DataFrame(rows)

def main():
    """计算三种 Q5 组合并验证综合得分回测。"""
    panel = load_factor_panel()
    base_results = pd.read_csv(
        OUTPUT_DIR / "backtest_results.csv",
        index_col="month",
    )

    results = {
        label: run_factor_portfolio(panel, factor_col, label)
        for label, factor_col in FACTORS.items()
    }

    pd.testing.assert_series_equal(
        results["combined"]["net_return"],
        base_results["net_return"],
        check_names=False,
    )

    print("三种 Q5 累计净收益（%）：")
    for label, result in results.items():
        cumulative = (1 + result["net_return"]).prod() - 1
        print(f"{label}: {cumulative * 100:.2f}")

    benchmark = (
        1 + base_results["benchmark_net_return"]
    ).prod() - 1
    print(f"benchmark: {benchmark * 100:.2f}")

    monthly = pd.DataFrame(index=base_results.index)

    for label, result in results.items():
        monthly[f"{label}_gross_return"] = result["gross_return"]
        monthly[f"{label}_net_return"] = result["net_return"]
        monthly[f"{label}_turnover"] = result["turnover"]
        monthly[f"{label}_excess_net"] = (
            result["net_return"]
            - base_results["benchmark_net_return"]
        )

    monthly["benchmark_net_return"] = (
        base_results["benchmark_net_return"]
    )

    summary = summarize_attribution(results, base_results)

    monthly_path = OUTPUT_DIR / "factor_attribution_monthly.csv"
    summary_path = OUTPUT_DIR / "factor_attribution_summary.csv"

    monthly.reset_index().to_csv(
        monthly_path,
        index=False,
        encoding="utf-8-sig",
    )
    summary.to_csv(
        summary_path,
        index=False,
        encoding="utf-8-sig",
    )

    print("\n归因汇总：")
    print(
        summary.pivot(
            index="strategy",
            columns="period",
            values="excess_net",
        ).mul(100).round(2).to_string()
    )

    print("\n逐月归因已保存：", monthly_path)
    print("归因汇总已保存：", summary_path)


if __name__ == "__main__":
    main()