"""
文件名: 15_greedy_divide_conquer_dp_backtracking.py
主题: 贪心 / 分治 / 动态规划基础 / 回溯基础（架构师视角：求解策略与工程化）

本文件用三个小例子把“求解范式”落到工程直觉：
- greedy：局部最优很快，但没满足性质就可能错
- divide and conquer：拆分子问题并合并结果，对应分片与聚合
- DP/backtracking：用空间换时间，或在解空间里搜索并剪枝

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from dataclasses import dataclass


def greedy_coin_change(amount: int, coins: list[int]) -> list[int]:
    # 贪心：每次尽量选最大的硬币
    # 注意：该策略并不总是最优，只在特定币制（如常见货币系统）下才成立
    coins = sorted(coins, reverse=True)
    # 概念：Greedy Choice（贪心选择）
    # 定义：贪心在每一步做一个局部最优选择，期望最终得到全局最优；前提是问题满足贪心选择性质。
    # 作用：这里每轮优先用最大硬币尽量凑金额，减少硬币数量（局部目标）。
    # 关联：在系统里类似“局部最优调度/就近路由”：速度快但可能整体最差；需要证明条件或接受近似。
    # 数据流：coins 降序 -> remain 从 amount 开始 -> 对每个面值 c 尽可能多次扣减 remain 并记录 -> remain 为 0 成功返回，否则失败返回 []。
    res: list[int] = []
    remain = amount
    for c in coins:
        while remain >= c:
            remain -= c
            res.append(c)
    return res if remain == 0 else []


def dp_coin_change_min_coins(amount: int, coins: list[int]) -> list[int]:
    # DP：求最少硬币数，并恢复方案
    # dp[x] = 最少硬币数
    INF = 10**9
    dp = [0] + [INF] * amount
    prev = [-1] * (amount + 1)  # 记录转移用的硬币
    # 概念：State + Transition（状态与转移）
    # 定义：DP 把问题拆成“状态”（这里是金额 x）并用转移方程从更小状态推到更大状态。
    # 作用：dp[x]=min(dp[x-c]+1)；prev[x] 记录本次选择的硬币 c，用于事后恢复具体方案。
    # 关联：这等价于“用空间换时间”：dp 表就是缓存/预计算；工程上要控制表规模（amount 大时会占内存/耗 CPU）。
    # 数据流：x 从 1..amount -> 枚举 coin c -> 若 x-c 可达则尝试更新 dp[x] 与 prev[x] -> 完成后从 prev 反向回溯得到硬币列表。
    for x in range(1, amount + 1):
        for c in coins:
            if x - c >= 0 and dp[x - c] + 1 < dp[x]:
                dp[x] = dp[x - c] + 1
                prev[x] = c
    if dp[amount] >= INF:
        return []
    res: list[int] = []
    cur = amount
    while cur > 0:
        c = prev[cur]
        if c == -1:
            return []
        res.append(c)
        cur -= c
    return res


def demo_greedy_vs_dp() -> None:
    print("\n=== 贪心 vs DP：同题不同范式 ===")
    coins = [1, 3, 4]
    amount = 6
    g = greedy_coin_change(amount, coins)
    d = dp_coin_change_min_coins(amount, coins)
    print(f"coins={coins}, amount={amount}")
    print("贪心结果:", g, "硬币数:", len(g))
    print("DP 最优:", d, "硬币数:", len(d))
    print("解释：对 [1,3,4]，贪心选 4+1+1=3 枚，但最优是 3+3=2 枚。")

    print("架构联想：贪心像‘局部最优调度’，快但可能不公平/不最优；DP 像‘全局最优规划’，稳但资源更贵。")


def divide_and_conquer_sum(arr: list[int]) -> int:
    # 分治示意：把数组拆分后分别求和再合并
    # 现实系统里，这种模式对应“分片计算 -> 汇总聚合”
    if not arr:
        return 0
    if len(arr) == 1:
        return arr[0]
    mid = len(arr) // 2
    # 概念：Divide and Conquer（分治）与合并（combine）
    # 定义：分治把问题拆成多个规模更小的子问题，分别求解后把结果合并为原问题答案。
    # 作用：这里把数组一分为二递归求和，再把两个子和相加得到总和。
    # 关联：系统里的分片计算/树形聚合就是分治的工程化；真实系统会用迭代/并行而不是深递归切片（避免大量临时数组与栈深）。
    # 数据流：arr -> 切成 arr[:mid] 与 arr[mid:] -> 递归求两部分和 -> combine 为加法 -> 返回总和。
    return divide_and_conquer_sum(arr[:mid]) + divide_and_conquer_sum(arr[mid:])


def demo_divide_and_conquer() -> None:
    print("\n=== 分治示意：分片计算与汇总 ===")
    arr = list(range(1, 9))
    print("数组:", arr)
    print("分治求和:", divide_and_conquer_sum(arr))
    print("架构联想：分片 + 并行 + 汇总是大规模系统的常见形态（MapReduce/树形聚合）。")


@dataclass(frozen=True)
class NQueensResult:
    solutions: int
    visited_states: int


def n_queens(n: int) -> NQueensResult:
    # 回溯：在 n*n 棋盘上放 n 个皇后，互不攻击
    # 这里只返回解数量，并统计访问状态数，观察搜索空间爆炸
    cols: set[int] = set()
    diag1: set[int] = set()  # r - c
    diag2: set[int] = set()  # r + c
    visited = 0
    solutions = 0

    def backtrack(r: int) -> None:
        nonlocal visited, solutions
        visited += 1
        if r == n:
            solutions += 1
            return
        for c in range(n):
            if c in cols or (r - c) in diag1 or (r + c) in diag2:
                continue  # 剪枝：冲突直接跳过
            cols.add(c)
            diag1.add(r - c)
            diag2.add(r + c)
            backtrack(r + 1)
            cols.remove(c)
            diag1.remove(r - c)
            diag2.remove(r + c)
        # 概念：Backtracking + Pruning（回溯与剪枝）
        # 定义：回溯是在解空间里 DFS 枚举；当发现当前部分解不可能导向可行解时，立刻停止扩展（剪枝）。
        # 作用：cols/diag1/diag2 是约束集合，O(1) 判断当前 (r,c) 是否冲突；remove 是“撤销选择”，恢复现场继续尝试其他列。
        # 关联：这类指数搜索在系统里对应组合爆炸（规则匹配/查询规划/枚举策略）；工程必须限制输入规模、做剪枝、设置超时与隔离。
        # 数据流：进入 backtrack(r) -> 遍历列 c -> 通过集合判断是否可放 -> add 记录占用 -> 递归到 r+1 -> 返回后 remove 回退 -> 尝试下一个 c。

    backtrack(0)
    return NQueensResult(solutions=solutions, visited_states=visited)


def demo_backtracking() -> None:
    print("\n=== 回溯示意：指数爆炸与剪枝 ===")
    for n in [4, 5, 6, 7]:
        res = n_queens(n)
        print(f"n={n}: solutions={res.solutions}, visited_states={res.visited_states}")
    print("解释：n 增大时状态数增长很快，工程上必须做剪枝、限制规模、超时与降级。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 看到贪心就上：没有证明/条件就可能错，线上错误比慢更致命。")
    print("2) DP 无脑开大表：表太大就是内存炸弹，会把系统拖入换页/GC 抖动。")
    print("3) 回溯不做剪枝：指数爆炸会迅速耗尽 CPU，触发全局超时与级联失败。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 算法范式的价值在于可迁移：分治对应分片与聚合，DP 对应缓存与预计算，回溯对应搜索与裁剪。")
    print("- 架构设计要把‘指数爆炸’当作风险源：限制输入规模、做剪枝、设超时、做隔离。")
    print("- 面试常问：贪心为什么可能错？DP 的状态如何定义？回溯如何剪枝？")


def main() -> None:
    demo_greedy_vs_dp()
    demo_divide_and_conquer()
    demo_backtracking()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
