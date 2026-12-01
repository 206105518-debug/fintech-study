"""项目 A 的公共数据读取函数。"""

import pandas as pd

from config import OUTPUT_DIR


def load_factor_panel():
    """读取完整因子面板。"""
    return pd.read_csv(
        OUTPUT_DIR / "factor_panel.csv",
        dtype={"股票代码": str},
    )
