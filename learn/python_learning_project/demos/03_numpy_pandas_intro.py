"""
文件名: 03_numpy_pandas_intro.py
主题: 数据分析入门示例（numpy / pandas 基础）

学习目标:
1. 认识 numpy 数组：向量化计算的核心
2. 认识 pandas DataFrame：表格数据处理
3. 掌握最小可运行的数据清洗与统计

核心概念:
- numpy：高性能数值计算（底层 C 实现，常用于科学计算）
- pandas：基于 numpy 的表格数据处理（ETL、分析）

运行方式（项目根目录）:
  pip install -r requirements.txt
  python -m python_learning_project.demos.03_numpy_pandas_intro
"""

from __future__ import annotations


def main() -> None:
    try:
        import numpy as np
        import pandas as pd
    except ModuleNotFoundError as exc:
        print("缺少依赖：numpy/pandas。请先安装：pip install -r requirements.txt")
        raise SystemExit(1) from exc

    print("=== 1) numpy：向量化计算 ===")
    a = np.array([1, 2, 3, 4])
    # [概念] numpy ndarray（连续内存数组）
    # 定义：ndarray 是 numpy 的核心数据结构，底层使用 C 的连续内存块存储，支持向量化运算（避免 Python 级 for 循环）。
    # 在此处作用：创建一维整型数组；后续的 *10 操作会在底层批量执行，通常由矢量化内核加速。
    # 数据流：Python 列表 -> numpy 将其拷贝/封装为连续内存 -> 执行广播乘法 -> 生成新数组对象 b。
    b = a * 10
    print("a =", a)
    print("b = a * 10 =>", b)

    print("\n=== 2) pandas：DataFrame ===")
    # [概念] pandas DataFrame（表格型数据结构）
    # 定义：基于 numpy 的二维、列标/行标索引的表格数据结构；每列可为不同 dtype。
    # 在此处作用：用字典构造一个包含 name 与 score 两列的 DataFrame，便于后续分组与过滤操作。
    # 数据流：字典键 -> 列名；字典值列表 -> 列向量；内部由 numpy 数组承载数据。
    df = pd.DataFrame(
        {
            "name": ["alice", "bob", "carol", "bob"],
            "score": [95, 60, 88, 70],
        }
    )
    print(df)

    print("\n=== 3) 最小清洗与统计 ===")
    # 真实场景：按 name 分组统计平均分
    # [概念] groupby + mean（分组聚合）
    # 定义：groupby 根据键将记录划分为若干组，再对每组执行聚合函数（如 mean/sum/count）。
    # 在此处作用：按 name 分组，计算每个 name 的平均 score；reset_index 将分组键从索引还原成列，便于展示/后续 join。
    # 数据流：DataFrame -> groupby("name") 生成 GroupBy 对象 -> 选择列 "score" -> mean 聚合 -> reset_index 构造新 DataFrame。
    grouped = df.groupby("name")["score"].mean().reset_index()
    print(grouped)

    # 过滤：找出低于 80 的记录
    # [概念] Boolean Indexing（布尔索引）
    # 定义：使用布尔 Series 选择 DataFrame 的子集，条件表达式会按元素返回 True/False。
    # 在此处作用：构造条件 df["score"] < 80，选出对应行为 True 的行。
    # 数据流：score 列向量 -> 逐元素比较 < 80 -> 生成布尔掩码 -> 应用于 DataFrame 得到过滤后的行。
    low = df[df["score"] < 80]
    print("\nscore < 80:\n", low)

    print(
        "\n=== 总结 ===\n"
        "- numpy 强在向量化与数值计算；pandas 强在表格数据清洗与分析。\n"
        "- 面试常问：为什么 numpy 快？答：底层 C 实现 + 连续内存 + 向量化。\n"
    )


if __name__ == "__main__":
    main()
