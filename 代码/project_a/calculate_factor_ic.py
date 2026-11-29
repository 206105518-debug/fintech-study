"""计算动量、ROE 和综合得分的月度 IC。"""

import pandas as pd

from config import OUTPUT_DIR

FACTOR_LABELS = {
    "momentum_z": "momentum",
    "ROE_z": "roe",
    "score": "score",
}

IC_COLUMNS = [
    "ic_momentum",
    "rank_ic_momentum",
    "ic_roe",
    "rank_ic_roe",
    "ic_score",
    "rank_ic_score",
]

def load_factor_panel():
    """读取完整因子面板。"""
    return pd.read_csv(
        OUTPUT_DIR / "factor_panel.csv",
        dtype={"股票代码": str},
    )


def calculate_monthly_ic(panel):
    """逐月计算因子值、排名与下期收益的相关系数。"""
    records = []

    for month, group in panel.groupby("month", sort=True):
        record = {
            "month": month,
            "stock_count": len(group),
        }

        for factor_col, label in FACTOR_LABELS.items():
            record[f"ic_{label}"] = group[factor_col].corr(
                group["future_return"],
                method="pearson",
                )
            record[f"rank_ic_{label}"] = (
                group[factor_col].rank()
                .corr(
                    group["future_return"].rank(),
                    method="pearson",
                )
            )

        records.append(record)

    return pd.DataFrame(records)

def summarize_ic(monthly_ic):
    """汇总 IC 均值、标准差和未年化 ICIR。"""
    summary = pd.DataFrame({
        "mean_ic": monthly_ic[IC_COLUMNS].mean(),
        "std_ic": monthly_ic[IC_COLUMNS].std(ddof=1),
        "positive_rate": monthly_ic[IC_COLUMNS].gt(0).mean(),
    })
    summary["icir"] = summary["mean_ic"] / summary["std_ic"]
    summary.index.name = "metric"
    return summary.reset_index()

def main():
    """读取面板并计算月度 IC。"""
    panel = load_factor_panel()
    monthly_ic = calculate_monthly_ic(panel)

    print("因子面板：", panel.shape)
    print("月份数：", panel["month"].nunique())
    print("IC 记录数：", len(monthly_ic))

    print("\n月度 IC：")
    print(monthly_ic.round(4).to_string(index=False))

    summary = summarize_ic(monthly_ic)

    print("\nIC 汇总：")
    print(summary.round(4).to_string(index=False))

    monthly_path = OUTPUT_DIR / "monthly_ic.csv"
    summary_path = OUTPUT_DIR / "factor_ic_summary.csv"

    monthly_ic.to_csv(
        monthly_path,
        index=False,
        encoding="utf-8-sig",
    )
    summary.to_csv(
        summary_path,
        index=False,
        encoding="utf-8-sig",
    )

    print("\n月度 IC 已保存：", monthly_path)
    print("IC 汇总已保存：", summary_path)


if __name__ == "__main__":
    main()