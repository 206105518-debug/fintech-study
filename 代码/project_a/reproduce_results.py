"""从已有本地输入重建项目 A 的全部派生结果。"""

import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "data"

CSV_OUTPUTS = [
    "monthly_returns.csv",
    "momentum_12_1_panel.csv",
    "factor_panel.csv",
    "group_returns.csv",
    "backtest_results.csv",
    "monthly_ic.csv",
    "factor_ic_summary.csv",
    "robustness_comparison.csv",
    "robustness_annual_returns.csv",
    "factor_attribution_monthly.csv",
    "factor_attribution_summary.csv",
]

PIPELINE_SCRIPTS = [
    "build_trade_calendar.py",
    "build_monthly_returns.py",
    "build_factor_panel.py",
    "build_roe_panel.py",
    "run_backtest.py",
    "factor_attribution.py",
    "calculate_factor_ic.py",
    "robustness_check.py",
    "plot_results.py",
]


def file_sha256(path):
    """计算文件 SHA-256。"""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot_outputs():
    """记录当前已有派生文件哈希。"""
    return {
        name: file_sha256(OUTPUT_DIR / name)
        for name in CSV_OUTPUTS
        if (OUTPUT_DIR / name).exists()
    }


def run_script(script_name):
    """使用当前 Python 解释器运行一个项目脚本。"""
    print(f"\n运行：{script_name}")
    env = os.environ.copy()

    if script_name == "plot_results.py":
        cache_dir = Path(tempfile.gettempdir()) / "project_a_matplotlib"
        cache_dir.mkdir(exist_ok=True)
        env["MPLCONFIGDIR"] = str(cache_dir)
        env["MPLBACKEND"] = "Agg"

    subprocess.run(
        [sys.executable, str(BASE_DIR / script_name)],
        cwd=BASE_DIR,
        env=env,
        check=True,
    )


def main():
    """重建结果并比较运行前后的 CSV 哈希。"""
    before = snapshot_outputs()

    for script_name in PIPELINE_SCRIPTS:
        run_script(script_name)

    after = snapshot_outputs()
    missing = [
        name for name in CSV_OUTPUTS
        if name not in after
    ]
    if missing:
        raise FileNotFoundError(f"缺少派生文件：{missing}")

    changed = [
        name for name, digest in before.items()
        if after[name] != digest
    ]
    if changed:
        raise AssertionError(f"以下输出发生变化：{changed}")

    figure_path = BASE_DIR / "figures" / "backtest_performance.png"
    if not figure_path.exists():
        raise FileNotFoundError(f"缺少图表：{figure_path}")

    print("\n复现验收通过")
    print(f"检查 CSV：{len(CSV_OUTPUTS)} 个")
    print(f"运行前已有并保持一致的 CSV：{len(before)} 个")
    print(f"图表：{figure_path}")


if __name__ == "__main__":
    main()