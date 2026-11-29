"""生成项目 A 的累计收益图和分组收益图。"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).parent
DATA_DIR = BASE / "data"
FIGURE_DIR = BASE / "figures"
FIGURE_DIR.mkdir(exist_ok=True)

plt.rcParams["font.sans-serif"] = [
    "Arial Unicode MS",
    "Heiti TC",
    "SimHei",
]
plt.rcParams["axes.unicode_minus"] = False


def load_results():
    """读取回测结果和分组收益。"""
    backtest = pd.read_csv(DATA_DIR / "backtest_results.csv")
    groups = pd.read_csv(
        DATA_DIR / "group_returns.csv",
        index_col=0,
    )
    robustness = pd.read_csv(
        DATA_DIR / "robustness_comparison.csv",
    )
    return backtest, groups,robustness


def plot_performance(backtest, groups, robustness):
    """绘制扣费后累计净值和分组平均收益。"""
    dates = pd.to_datetime(robustness["month"])
    start_month = robustness["month"].min()
    end_month = robustness["month"].max()

    q5_net = (1 + robustness["Q5_net"]).cumprod()
    g3_net = (1 + robustness["G3_net"]).cumprod()
    trim_net = (1 + robustness["trim_net"]).cumprod()
    benchmark_net = (
        1 + robustness["benchmark_net"]
    ).cumprod()

    fig, axes = plt.subplots(
        nrows=1,
        ncols=2,
        figsize=(13, 5),
    )

    axes[0].plot(
        dates,
        q5_net,
        marker="o",
        label="五组 Q5（扣费后）",
    )
    axes[0].plot(
        dates,
        g3_net,
        marker="s",
        label="三组 G3（扣费后）",
    )
    axes[0].plot(
        dates,
        trim_net,
        marker="^",
        label="剔除极值 Q5（扣费后）",
    )
    axes[0].plot(
        dates,
        benchmark_net,
        marker="o",
        linestyle="--",
        label="等权基准（扣费后）",
    )
    axes[0].set_title(
        f"累计净值（{start_month} 至 {end_month}）"
    )
    axes[0].set_xlabel("月份")
    axes[0].set_ylabel("累计净值")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    average_returns = groups.mean()
    axes[1].bar(
        average_returns.index,
        average_returns.values * 100,
    )
    axes[1].set_title("Q1–Q5 平均月度收益")
    axes[1].set_xlabel("分组")
    axes[1].set_ylabel("平均月度收益（%）")
    axes[1].grid(axis="y", alpha=0.3)

    fig.tight_layout()

    output_path = FIGURE_DIR / "backtest_performance.png"
    fig.savefig(output_path, dpi=160, bbox_inches="tight")
    plt.close(fig)

    print("图表已保存：", output_path)
    print("\nQ1–Q5 平均月度收益（%）：")
    print((average_returns * 100).round(2).to_string())


def main():
    """运行图表生成。"""
    backtest, groups, robustness = load_results()
    plot_performance(backtest, groups, robustness)

if __name__ == "__main__":
    main()