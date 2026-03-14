"""
文件名: 06_dynamic_programming_basics.py
主题: 动态规划基础 (Dynamic Programming)

学习目标:
1. 理解动态规划的基本原理和思想
2. 掌握经典动态规划问题的实现
3. 理解动态规划在系统设计中的应用

核心概念详解:
- 动态规划: 一种通过将原问题分解为相对简单的子问题，先求解子问题，然后从这些子问题的解得到原问题解的方法
- 重叠子问题: 问题可以分解为具有重叠子问题的结构，即不同的子问题具有相同的子子问题
- 最优子结构: 问题的最优解包含其子问题的最优解
- 状态: 描述问题当前情况的变量集合
- 状态转移方程: 描述状态之间如何转移的方程
- 记忆化搜索: 一种通过缓存子问题结果来避免重复计算的技术

相关概念:
- 贪心算法: 每次选择当前最优，不考虑未来影响
- 分治算法: 将问题分解为独立的子问题
- 回溯算法: 通过尝试所有可能的解来找到最优解

复杂度分析:
- 时间复杂度: 通常为 O(n²) 或 O(n³)，具体取决于问题
- 空间复杂度: 通常为 O(n) 或 O(n²)，可以通过空间优化减少
- 最坏情况: 与时间复杂度相同

工程意义:
- 在优化问题中应用（如资源分配、路径规划）
- 在字符串处理中应用（如编辑距离、最长公共子序列）
- 在金融领域应用（如投资组合优化、风险管理）
- 在人工智能中应用（如强化学习、马尔可夫决策过程）

架构关联:
- 影响系统的决策效率和资源利用
- 在缓存系统中，动态规划思想可用于优化缓存策略
- 在分布式系统中，动态规划可用于任务调度和负载均衡

注意:
- 这是教学实现，工业级实现可能会有更多优化
- 动态规划的关键在于找到正确的状态定义和状态转移方程
"""


def fibonacci(n):
    """
    斐波那契数列 - 动态规划入门
    问题: 计算第n个斐波那契数
    状态定义: dp[i] 表示第i个斐波那契数
    状态转移方程: dp[i] = dp[i-1] + dp[i-2]
    时间复杂度: O(n)
    空间复杂度: O(n)，可优化为 O(1)
    """
    if n <= 0:
        return 0
    if n == 1:
        return 1
    
    # 基础实现
    dp = [0] * (n + 1)
    dp[1] = 1
    
    for i in range(2, n + 1):
        dp[i] = dp[i-1] + dp[i-2]
    
    return dp[n]

def fibonacci_optimized(n):
    """
    斐波那契数列 - 空间优化版本
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    if n <= 0:
        return 0
    if n == 1:
        return 1
    
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    
    return b


def climb_stairs(n):
    """
    爬楼梯问题 - 动态规划
    问题: 有n阶楼梯，每次可以爬1或2阶，有多少种不同的方法
    状态定义: dp[i] 表示爬到第i阶的方法数
    状态转移方程: dp[i] = dp[i-1] + dp[i-2]
    时间复杂度: O(n)
    空间复杂度: O(n)，可优化为 O(1)
    """
    if n <= 0:
        return 0
    if n == 1:
        return 1
    if n == 2:
        return 2
    
    dp = [0] * (n + 1)
    dp[1] = 1
    dp[2] = 2
    
    for i in range(3, n + 1):
        dp[i] = dp[i-1] + dp[i-2]
    
    return dp[n]


def climb_stairs_optimized(n):
    """
    爬楼梯问题 - 空间优化版本
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    if n <= 0:
        return 0
    if n == 1:
        return 1
    if n == 2:
        return 2
    
    a, b = 1, 2
    for _ in range(3, n + 1):
        a, b = b, a + b
    
    return b


def longest_increasing_subsequence(nums):
    """
    最长递增子序列 - 动态规划
    问题: 找到给定数组中最长的递增子序列的长度
    状态定义: dp[i] 表示以nums[i]结尾的最长递增子序列的长度
    状态转移方程: dp[i] = max(dp[j] + 1) 其中 j < i 且 nums[j] < nums[i]
    时间复杂度: O(n²)
    空间复杂度: O(n)
    """
    if not nums:
        return 0
    
    n = len(nums)
    dp = [1] * n
    
    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    
    return max(dp)


def longest_common_subsequence(text1, text2):
    """
    最长公共子序列 - 动态规划
    问题: 找到两个字符串的最长公共子序列的长度
    状态定义: dp[i][j] 表示text1的前i个字符和text2的前j个字符的最长公共子序列长度
    状态转移方程: 
        if text1[i-1] == text2[j-1]: dp[i][j] = dp[i-1][j-1] + 1
        else: dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    时间复杂度: O(m*n)
    空间复杂度: O(m*n)，可优化为 O(min(m,n))
    """
    m, n = len(text1), len(text2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if text1[i-1] == text2[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    
    return dp[m][n]


def knapsack_01(weights, values, capacity):
    """
    0-1背包问题 - 动态规划
    问题: 给定物品的重量和价值，在背包容量限制下，选择物品使得总价值最大
    状态定义: dp[i][j] 表示前i个物品，容量为j时的最大价值
    状态转移方程: 
        if weights[i-1] <= j: dp[i][j] = max(dp[i-1][j], dp[i-1][j-weights[i-1]] + values[i-1])
        else: dp[i][j] = dp[i-1][j]
    时间复杂度: O(n*capacity)
    空间复杂度: O(n*capacity)，可优化为 O(capacity)
    """
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    
    for i in range(1, n + 1):
        for j in range(1, capacity + 1):
            if weights[i-1] <= j:
                dp[i][j] = max(dp[i-1][j], dp[i-1][j-weights[i-1]] + values[i-1])
            else:
                dp[i][j] = dp[i-1][j]
    
    return dp[n][capacity]

def knapsack_01_optimized(weights, values, capacity):
    """
    0-1背包问题 - 空间优化版本
    时间复杂度: O(n*capacity)
    空间复杂度: O(capacity)
    """
    n = len(weights)
    dp = [0] * (capacity + 1)
    
    for i in range(n):
        # 逆序遍历，避免重复使用物品
        for j in range(capacity, weights[i] - 1, -1):
            dp[j] = max(dp[j], dp[j - weights[i]] + values[i])
    
    return dp[capacity]


def coin_change(coins, amount):
    """
    零钱兑换问题 - 动态规划
    问题: 用最少的硬币数量兑换给定金额
    状态定义: dp[i] 表示兑换金额i所需的最少硬币数量
    状态转移方程: dp[i] = min(dp[i - coin] + 1) 其中 coin <= i
    时间复杂度: O(n*amount)
    空间复杂度: O(amount)
    """
    # 初始化dp数组，默认值为无穷大
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0  # 兑换金额0需要0个硬币
    
    for i in range(1, amount + 1):
        for coin in coins:
            if coin <= i:
                dp[i] = min(dp[i], dp[i - coin] + 1)
    
    return dp[amount] if dp[amount] != float('inf') else -1


def edit_distance(word1, word2):
    """
    编辑距离问题 - 动态规划
    问题: 计算将word1转换为word2所需的最少操作次数（插入、删除、替换）
    状态定义: dp[i][j] 表示word1的前i个字符和word2的前j个字符的编辑距离
    状态转移方程: 
        if word1[i-1] == word2[j-1]: dp[i][j] = dp[i-1][j-1]
        else: dp[i][j] = min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]) + 1
    时间复杂度: O(m*n)
    空间复杂度: O(m*n)，可优化为 O(min(m,n))
    """
    m, n = len(word1), len(word2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    
    # 初始化边界条件
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if word1[i-1] == word2[j-1]:
                dp[i][j] = dp[i-1][j-1]
            else:
                dp[i][j] = min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]) + 1
    
    return dp[m][n]


# 错误示例与常见误区
def incorrect_fibonacci():
    """
    错误示例：递归计算斐波那契数列
    问题：存在大量重复计算，时间复杂度为 O(2^n)
    """
    def fib_recursive(n):
        if n <= 0:
            return 0
        if n == 1:
            return 1
        return fib_recursive(n-1) + fib_recursive(n-2)
    
    import time
    start = time.time()
    result = fib_recursive(35)
    end = time.time()
    print(f"递归计算斐波那契数列 (n=35): {result}，耗时: {end - start:.6f}秒")
    
    start = time.time()
    result = fibonacci_optimized(35)
    end = time.time()
    print(f"动态规划计算斐波那契数列 (n=35): {result}，耗时: {end - start:.6f}秒")

def incorrect_knapsack():
    """
    错误示例：0-1背包问题的错误实现
    问题：正序遍历导致物品被重复使用
    """
    def faulty_knapsack(weights, values, capacity):
        n = len(weights)
        dp = [0] * (capacity + 1)
        
        for i in range(n):
            # 错误：正序遍历，物品会被重复使用
            for j in range(weights[i], capacity + 1):
                dp[j] = max(dp[j], dp[j - weights[i]] + values[i])
        
        return dp[capacity]
    
    weights = [1, 3, 4]
    values = [15, 20, 30]
    capacity = 4
    
    correct_result = knapsack_01_optimized(weights, values, capacity)
    faulty_result = faulty_knapsack(weights, values, capacity)
    
    print(f"正确结果: {correct_result}")
    print(f"错误结果（物品被重复使用）: {faulty_result}")


def main():
    """
    示例运行
    """
    # 测试斐波那契数列
    print("=== 斐波那契数列 ===")
    n = 10
    print(f"第{n}个斐波那契数: {fibonacci(n)}")
    print(f"优化版本: {fibonacci_optimized(n)}")
    
    # 测试爬楼梯问题
    print("\n=== 爬楼梯问题 ===")
    n = 5
    print(f"{n}阶楼梯的方法数: {climb_stairs(n)}")
    print(f"优化版本: {climb_stairs_optimized(n)}")
    
    # 测试最长递增子序列
    print("\n=== 最长递增子序列 ===")
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    print(f"数组: {nums}")
    print(f"最长递增子序列长度: {longest_increasing_subsequence(nums)}")
    
    # 测试最长公共子序列
    print("\n=== 最长公共子序列 ===")
    text1 = "abcde"
    text2 = "ace"
    print(f"字符串1: {text1}")
    print(f"字符串2: {text2}")
    print(f"最长公共子序列长度: {longest_common_subsequence(text1, text2)}")
    
    # 测试0-1背包问题
    print("\n=== 0-1背包问题 ===")
    weights = [1, 3, 4, 5]
    values = [1, 4, 5, 7]
    capacity = 7
    print(f"物品重量: {weights}")
    print(f"物品价值: {values}")
    print(f"背包容量: {capacity}")
    print(f"最大价值: {knapsack_01(weights, values, capacity)}")
    print(f"优化版本: {knapsack_01_optimized(weights, values, capacity)}")
    
    # 测试零钱兑换问题
    print("\n=== 零钱兑换问题 ===")
    coins = [1, 2, 5]
    amount = 11
    print(f"硬币: {coins}")
    print(f"金额: {amount}")
    print(f"最少硬币数量: {coin_change(coins, amount)}")
    
    # 测试编辑距离
    print("\n=== 编辑距离 ===")
    word1 = "horse"
    word2 = "ros"
    print(f"字符串1: {word1}")
    print(f"字符串2: {word2}")
    print(f"编辑距离: {edit_distance(word1, word2)}")
    
    # 测试错误示例
    print("\n=== 错误示例测试 ===")
    incorrect_fibonacci()
    incorrect_knapsack()


if __name__ == "__main__":
    main()


"""
性能分析:
- 斐波那契数列:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)（优化版本）
  - 优点: 线性时间复杂度，避免了递归的重复计算

- 爬楼梯问题:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)（优化版本）
  - 优点: 简单高效，适用于实际应用

- 最长递增子序列:
  - 时间复杂度: O(n²)
  - 空间复杂度: O(n)
  - 优点: 能处理任意长度的序列
  - 缺点: 对于长序列效率较低

- 最长公共子序列:
  - 时间复杂度: O(m*n)
  - 空间复杂度: O(m*n)
  - 优点: 能处理任意长度的字符串

- 0-1背包问题:
  - 时间复杂度: O(n*capacity)
  - 空间复杂度: O(capacity)（优化版本）
  - 优点: 能处理中等规模的问题
  - 缺点: 当capacity很大时，时间复杂度会很高

- 零钱兑换问题:
  - 时间复杂度: O(n*amount)
  - 空间复杂度: O(amount)
  - 优点: 能处理各种硬币系统

- 编辑距离:
  - 时间复杂度: O(m*n)
  - 空间复杂度: O(m*n)
  - 优点: 能处理任意长度的字符串

工程应用场景:
1. 资源分配:
   - 预算分配: 优化有限预算的使用
   - 人员调度: 优化人员分配以最大化效率
   - 设备配置: 优化设备配置以最小化成本

2. 路径规划:
   - 最短路径: 如导航系统中的路径规划
   - 旅行商问题: 优化旅行路线
   - 网络路由: 优化网络数据包传输路径

3. 字符串处理:
   - 拼写检查: 计算单词与词典中单词的编辑距离
   - DNA序列比对: 计算DNA序列的相似度
   - 自然语言处理: 文本相似度计算

4. 金融领域:
   - 投资组合优化: 选择最优的投资组合
   - 风险管理: 评估和管理风险
   - 期权定价: 计算金融衍生品的价格

5. 人工智能:
   - 强化学习: 马尔可夫决策过程中的价值函数估计
   - 决策树: 构建最优决策树
   - 神经网络: 训练过程中的优化

6. 缓存系统:
   - 缓存替换策略: 如LRU、LFU等
   - 缓存预热: 优化缓存内容

架构视角总结:
- 动态规划在系统设计中的价值:
  - 优化决策: 帮助系统做出最优决策
  - 资源利用: 最大化资源利用效率
  - 性能优化: 减少重复计算，提高系统性能

- 在分布式系统中:
  - 任务调度: 优化任务分配和执行顺序
  - 负载均衡: 动态调整负载分配
  - 资源管理: 优化资源分配 across distributed nodes

- 在实时系统中:
  - 实时决策: 如自动驾驶中的路径规划
  - 资源调度: 实时调整资源分配

- 注意事项:
  - 状态定义的选择对算法效率有很大影响
  - 空间优化对于处理大规模问题非常重要
  - 动态规划可能不适合处理某些NP难问题的大规模实例

面试问法:
1. 解释动态规划的基本原理和适用条件
2. 动态规划与贪心算法的区别
3. 如何设计动态规划算法的状态和状态转移方程
4. 斐波那契数列的动态规划实现及其时间复杂度
5. 0-1背包问题的动态规划解决方案
6. 最长递增子序列的动态规划实现
7. 编辑距离的动态规划实现
8. 动态规划在系统设计中的应用

延伸学习建议:
1. 学习高级动态规划技术，如状态压缩、数位DP、区间DP等
2. 学习动态规划在图算法中的应用，如最短路径问题
3. 了解动态规划在机器学习中的应用，如强化学习
4. 实践项目：实现一个基于动态规划的资源调度系统
5. 研究动态规划的近似算法，用于处理大规模问题
6. 学习如何在实际系统中平衡动态规划的时间和空间复杂度
"""
