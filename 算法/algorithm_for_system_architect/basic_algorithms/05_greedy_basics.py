"""
文件名: 05_greedy_basics.py
主题: 贪心算法基础 (Greedy Algorithm)

学习目标:
1. 理解贪心算法的基本原理和思想
2. 掌握经典贪心算法的实现
3. 理解贪心算法在系统设计中的应用

核心概念详解:
- 贪心算法: 在每一步选择中都采取在当前状态下最好或最优的选择，从而希望导致结果是全局最好或最优的算法
- 局部最优: 每一步都选择当前看起来最好的选项
- 全局最优: 通过局部最优的选择，最终达到全局最优的结果
- 贪心选择性质: 问题的整体最优解可以通过一系列局部最优的选择来达到
- 最优子结构: 问题的最优解包含其子问题的最优解

相关概念:
- 动态规划: 与贪心算法类似，但动态规划会考虑所有可能的选择，而贪心算法只考虑当前最优选择
- 回溯算法: 通过尝试所有可能的选择来找到最优解，通常时间复杂度较高
- 分治算法: 将问题分解为子问题，递归解决子问题

复杂度分析:
- 时间复杂度: 取决于具体问题，通常为 O(n log n)（排序操作）或 O(n)
- 空间复杂度: 通常为 O(n) 或 O(1)
- 最坏情况: 贪心算法可能无法得到全局最优解，具体取决于问题特性

工程意义:
- 在资源分配问题中应用（如任务调度）
- 在网络路由中应用（如最短路径算法）
- 在数据压缩中应用（如霍夫曼编码）
- 在图算法中应用（如最小生成树）

架构关联:
- 影响系统的资源利用效率
- 在实时系统中，贪心算法的快速决策能力非常重要
- 在分布式系统中，贪心算法可用于负载均衡

注意:
- 这是教学实现，工业级实现可能会有更多优化
- 贪心算法并不适用于所有问题，需要验证贪心选择性质和最优子结构
"""

import heapq
from collections import defaultdict


def activity_selection(activities):
    """
    活动选择问题 - 贪心算法
    问题: 给定一组活动，每个活动有开始时间和结束时间，选择最多的互不重叠的活动
    贪心策略: 每次选择结束时间最早的活动
    时间复杂度: O(n log n)（排序）
    """
    # 按结束时间排序
    activities.sort(key=lambda x: x[1])
    
    selected = []
    last_end = -1
    
    for activity in activities:
        start, end = activity
        # 如果当前活动的开始时间大于等于上一个活动的结束时间，则选择
        if start >= last_end:
            selected.append(activity)
            last_end = end
    
    return selected


def huffman_coding(freq):
    """
    霍夫曼编码 - 贪心算法
    问题: 给定字符频率，构建最优前缀编码树
    贪心策略: 每次选择频率最小的两个节点合并
    时间复杂度: O(n log n)（优先队列操作）
    """
    # 构建最小堆
    heap = [[weight, [char, '']] for char, weight in freq.items()]
    heapq.heapify(heap)
    
    while len(heap) > 1:
        # 取出频率最小的两个节点
        lo = heapq.heappop(heap)
        hi = heapq.heappop(heap)
        
        # 为左子树添加0，右子树添加1
        for pair in lo[1:]:
            pair[1] = '0' + pair[1]
        for pair in hi[1:]:
            pair[1] = '1' + pair[1]
        
        # 合并两个节点
        heapq.heappush(heap, [lo[0] + hi[0]] + lo[1:] + hi[1:])
    
    # 生成编码字典
    huffman_code = {char: code for char, code in heap[0][1:]}
    return huffman_code


def kruskal_mst(graph):
    """
    Kruskal算法 - 最小生成树
    问题: 找到连接所有顶点的最小权值边的集合
    贪心策略: 每次选择最小权值的边，确保不形成环
    时间复杂度: O(E log E)（排序）
    """
    # 并查集数据结构
    class UnionFind:
        def __init__(self, vertices):
            self.parent = {v: v for v in vertices}
            self.rank = {v: 0 for v in vertices}
        
        def find(self, v):
            if self.parent[v] != v:
                self.parent[v] = self.find(self.parent[v])
            return self.parent[v]
        
        def union(self, v1, v2):
            root1 = self.find(v1)
            root2 = self.find(v2)
            
            if root1 != root2:
                if self.rank[root1] < self.rank[root2]:
                    self.parent[root1] = root2
                else:
                    self.parent[root2] = root1
                    if self.rank[root1] == self.rank[root2]:
                        self.rank[root1] += 1
    
    # 提取所有边并按权值排序
    edges = []
    vertices = set()
    
    for u in graph:
        vertices.add(u)
        for v, weight in graph[u].items():
            edges.append((weight, u, v))
    
    edges.sort()  # 按权值排序
    
    uf = UnionFind(vertices)
    mst = []
    total_weight = 0
    
    for weight, u, v in edges:
        # 如果两个顶点不在同一个集合中，添加这条边
        if uf.find(u) != uf.find(v):
            uf.union(u, v)
            mst.append((u, v, weight))
            total_weight += weight
    
    return mst, total_weight


def prim_mst(graph, start):
    """
    Prim算法 - 最小生成树
    问题: 找到连接所有顶点的最小权值边的集合
    贪心策略: 从起始顶点开始，每次选择连接已选顶点和未选顶点的最小权值边
    时间复杂度: O(E log V)（优先队列操作）
    """
    visited = set()
    mst = []
    total_weight = 0
    
    # 优先队列，存储 (权重, 起点, 终点)
    heap = []
    
    # 从起始顶点开始
    visited.add(start)
    for neighbor, weight in graph[start].items():
        heapq.heappush(heap, (weight, start, neighbor))
    
    while heap and len(visited) < len(graph):
        weight, u, v = heapq.heappop(heap)
        
        # 如果终点未访问过，添加这条边
        if v not in visited:
            visited.add(v)
            mst.append((u, v, weight))
            total_weight += weight
            
            # 将新顶点的边加入优先队列
            for neighbor, w in graph[v].items():
                if neighbor not in visited:
                    heapq.heappush(heap, (w, v, neighbor))
    
    return mst, total_weight


def dijkstra_shortest_path(graph, start):
    """
    Dijkstra算法 - 单源最短路径
    问题: 找到从起始顶点到所有其他顶点的最短路径
    贪心策略: 每次选择当前距离最小的未处理顶点
    时间复杂度: O(E log V)（优先队列操作）
    """
    # 初始化距离字典
    distances = {vertex: float('inf') for vertex in graph}
    distances[start] = 0
    
    # 优先队列，存储 (距离, 顶点)
    heap = [(0, start)]
    
    while heap:
        current_distance, current_vertex = heapq.heappop(heap)
        
        # 如果当前距离大于已知距离，跳过
        if current_distance > distances[current_vertex]:
            continue
        
        # 遍历相邻顶点
        for neighbor, weight in graph[current_vertex].items():
            distance = current_distance + weight
            
            # 如果找到更短的路径，更新距离
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                heapq.heappush(heap, (distance, neighbor))
    
    return distances


def coin_change(coins, amount):
    """
    零钱兑换问题 - 贪心算法
    问题: 用最少的硬币数量兑换给定金额
    贪心策略: 每次选择最大面值的硬币
    注意: 此方法仅适用于某些硬币系统，如美国硬币系统
    时间复杂度: O(n)
    """
    # 按面值降序排序
    coins.sort(reverse=True)
    count = 0
    result = []
    
    for coin in coins:
        while amount >= coin:
            amount -= coin
            count += 1
            result.append(coin)
    
    # 如果无法兑换，返回-1
    return result if amount == 0 else -1


def fractional_knapsack(items, capacity):
    """
    分数背包问题 - 贪心算法
    问题: 在背包容量限制下，选择物品使得总价值最大，可以选择物品的一部分
    贪心策略: 每次选择单位重量价值最高的物品
    时间复杂度: O(n log n)（排序）
    """
    # 计算每个物品的单位重量价值，并按降序排序
    items.sort(key=lambda x: x[1]/x[0], reverse=True)  # x[0]是重量，x[1]是价值
    
    total_value = 0
    selected = []
    
    for weight, value in items:
        if capacity >= weight:
            # 可以完全放入
            selected.append((weight, value, 1.0))  # 1.0表示全部放入
            total_value += value
            capacity -= weight
        else:
            # 只能放入一部分
            fraction = capacity / weight
            selected.append((weight, value, fraction))
            total_value += value * fraction
            capacity = 0
            break
    
    return total_value, selected


# 错误示例与常见误区
def incorrect_coin_change():
    """
    错误示例：贪心算法在零钱兑换问题中的局限性
    问题：对于某些硬币系统，贪心算法无法得到最优解
    """
    # 例如，硬币系统 [1, 3, 4]，目标金额 6
    # 贪心算法会选择 4 + 1 + 1 = 3枚硬币
    # 最优解是 3 + 3 = 2枚硬币
    coins = [1, 3, 4]
    amount = 6
    
    result = coin_change(coins, amount)
    print(f"贪心算法结果: {result}，硬币数量: {len(result) if result != -1 else -1}")
    print("最优解: [3, 3]，硬币数量: 2")

def incorrect_activity_selection():
    """
    错误示例：活动选择问题的错误贪心策略
    问题：选择开始时间最早的活动，而不是结束时间最早的活动
    """
    def faulty_activity_selection(activities):
        # 错误的贪心策略：按开始时间排序
        activities.sort(key=lambda x: x[0])
        
        selected = []
        last_end = -1
        
        for activity in activities:
            start, end = activity
            if start >= last_end:
                selected.append(activity)
                last_end = end
        
        return selected
    
    # 测试案例
    activities = [(1, 4), (0, 6), (5, 7), (3, 8), (5, 9), (6, 10), (8, 11)]
    correct_result = activity_selection(activities)
    faulty_result = faulty_activity_selection(activities)
    
    print(f"正确结果（按结束时间排序）: {correct_result}，数量: {len(correct_result)}")
    print(f"错误结果（按开始时间排序）: {faulty_result}，数量: {len(faulty_result)}")


def main():
    """
    示例运行
    """
    # 测试活动选择问题
    print("=== 活动选择问题 ===")
    activities = [(1, 4), (0, 6), (5, 7), (3, 8), (5, 9), (6, 10), (8, 11)]
    selected = activity_selection(activities)
    print(f"可选活动: {activities}")
    print(f"选择的活动: {selected}")
    print(f"活动数量: {len(selected)}")
    
    # 测试霍夫曼编码
    print("\n=== 霍夫曼编码 ===")
    freq = {'a': 5, 'b': 9, 'c': 12, 'd': 13, 'e': 16, 'f': 45}
    huffman_code = huffman_coding(freq)
    print(f"字符频率: {freq}")
    print(f"霍夫曼编码: {huffman_code}")
    
    # 测试Kruskal算法
    print("\n=== Kruskal算法 - 最小生成树 ===")
    graph = {
        'A': {'B': 1, 'C': 3},
        'B': {'A': 1, 'C': 2, 'D': 4},
        'C': {'A': 3, 'B': 2, 'D': 5},
        'D': {'B': 4, 'C': 5}
    }
    mst, total_weight = kruskal_mst(graph)
    print(f"图: {graph}")
    print(f"最小生成树: {mst}")
    print(f"总权重: {total_weight}")
    
    # 测试Prim算法
    print("\n=== Prim算法 - 最小生成树 ===")
    mst, total_weight = prim_mst(graph, 'A')
    print(f"最小生成树: {mst}")
    print(f"总权重: {total_weight}")
    
    # 测试Dijkstra算法
    print("\n=== Dijkstra算法 - 最短路径 ===")
    graph = {
        'A': {'B': 1, 'C': 4},
        'B': {'A': 1, 'C': 2, 'D': 5},
        'C': {'A': 4, 'B': 2, 'D': 1},
        'D': {'B': 5, 'C': 1}
    }
    distances = dijkstra_shortest_path(graph, 'A')
    print(f"图: {graph}")
    print(f"从A出发的最短路径: {distances}")
    
    # 测试零钱兑换
    print("\n=== 零钱兑换 ===")
    coins = [1, 5, 10, 25]
    amount = 63
    result = coin_change(coins, amount)
    print(f"硬币: {coins}")
    print(f"金额: {amount}")
    print(f"兑换结果: {result}")
    print(f"硬币数量: {len(result) if result != -1 else -1}")
    
    # 测试分数背包
    print("\n=== 分数背包问题 ===")
    items = [(10, 60), (20, 100), (30, 120)]  # (重量, 价值)
    capacity = 50
    total_value, selected = fractional_knapsack(items, capacity)
    print(f"物品: {items}")
    print(f"背包容量: {capacity}")
    print(f"总价值: {total_value}")
    print(f"选择的物品: {selected}")
    
    # 测试错误示例
    print("\n=== 错误示例测试 ===")
    incorrect_coin_change()
    incorrect_activity_selection()


if __name__ == "__main__":
    main()


"""
性能分析:
- 活动选择问题:
  - 时间复杂度: O(n log n)，主要来自排序
  - 空间复杂度: O(n)
  - 优点: 简单高效，能得到最优解

- 霍夫曼编码:
  - 时间复杂度: O(n log n)，来自优先队列操作
  - 空间复杂度: O(n)
  - 优点: 生成最优前缀码，压缩率高

- Kruskal算法:
  - 时间复杂度: O(E log E)，来自边的排序
  - 空间复杂度: O(E + V)
  - 优点: 适用于稀疏图

- Prim算法:
  - 时间复杂度: O(E log V)，来自优先队列操作
  - 空间复杂度: O(V)
  - 优点: 适用于稠密图

- Dijkstra算法:
  - 时间复杂度: O(E log V)，来自优先队列操作
  - 空间复杂度: O(V)
  - 优点: 高效求解单源最短路径问题

- 零钱兑换问题:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 简单高效
  - 缺点: 仅适用于某些硬币系统

- 分数背包问题:
  - 时间复杂度: O(n log n)，来自排序
  - 空间复杂度: O(n)
  - 优点: 能得到最优解

工程应用场景:
1. 资源分配:
   - 任务调度: 选择最优的任务执行顺序
   - CPU调度: 如最短作业优先算法
   - 内存分配: 选择最合适的内存块

2. 网络路由:
   - 路由算法: 如OSPF协议使用Dijkstra算法
   - 流量工程: 优化网络流量分配

3. 数据压缩:
   - 霍夫曼编码: 用于文件压缩（如ZIP格式）
   - 行程长度编码: 用于简单数据压缩

4. 图算法:
   - 最小生成树: 用于网络设计、电路设计
   - 最短路径: 用于导航系统、物流规划

5. 金融领域:
   - 投资组合优化: 选择最优的投资组合
   - 算法交易: 实时决策交易策略

6. 供应链管理:
   - 库存管理: 优化库存水平
   - 物流配送: 优化路线规划

架构视角总结:
- 贪心算法在系统设计中的价值:
  - 决策速度快: 适合实时系统和在线算法
  - 实现简单: 代码复杂度低，维护成本低
  - 空间效率高: 通常不需要存储中间状态

- 在分布式系统中:
  - 负载均衡: 每次将任务分配给当前负载最小的节点
  - 资源调度: 优化资源利用率

- 在实时系统中:
  - 实时决策: 如自动驾驶中的路径规划
  - 流媒体传输: 自适应码率调整

- 注意事项:
  - 贪心算法并不适用于所有问题，需要验证贪心选择性质
  - 在某些情况下，贪心算法可能无法得到全局最优解
  - 对于复杂问题，可能需要结合其他算法思想

面试问法:
1. 解释贪心算法的基本思想和适用条件
2. 贪心算法与动态规划的区别
3. 如何证明贪心算法能得到最优解
4. 霍夫曼编码的工作原理和应用场景
5. Kruskal和Prim算法的区别和适用场景
6. Dijkstra算法的时间复杂度分析和优化方法
7. 贪心算法在零钱兑换问题中的局限性
8. 分数背包问题和0-1背包问题的区别

延伸学习建议:
1. 学习贪心算法的证明方法，如数学归纳法
2. 学习更多贪心算法的应用，如任务调度、区间调度
3. 了解贪心算法在机器学习中的应用，如特征选择
4. 实践项目：实现一个基于贪心算法的任务调度系统
5. 研究贪心算法的近似算法，用于NP难问题
6. 学习如何在实际系统中平衡贪心策略和全局优化
"""
