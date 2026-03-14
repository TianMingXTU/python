"""
文件名: 03_shortest_path_basics.py
主题: 最短路径基础（Shortest Path Basics）

学习目标:
1. 理解最短路径算法的概念和工作原理
2. 掌握常见最短路径算法的实现方法
3. 理解最短路径算法在系统设计中的应用

核心概念详解:
- 最短路径：从起点到终点的路径中，边权之和最小的路径
- 单源最短路径：从一个起点到所有其他顶点的最短路径
- 多源最短路径：从所有顶点到所有其他顶点的最短路径
- 边权：图中边的权重，可以表示距离、时间、成本等

相关概念:
- 有向图：边有方向的图
- 无向图：边无方向的图
- 正权图：所有边的权重都为正数的图
- 负权图：存在边的权重为负数的图
- 负权环：一个环的总权重为负数的环

复杂度分析:
- 时间复杂度：
  - Dijkstra算法：O(E log V)，其中V是顶点数，E是边数
  - Bellman-Ford算法：O(V E)
  - Floyd-Warshall算法：O(V³)
- 空间复杂度：O(V²) 或 O(V + E)
- 最坏情况：与平均情况相同

工程意义:
- 在导航系统中计算最短路径
- 在网络路由中计算最佳路径
- 在物流系统中优化运输路线
- 在社交网络中计算人与人之间的最短关系路径

架构关联:
- 它如何影响系统性能：高效的最短路径算法可以提高系统响应速度
- 它如何影响系统扩展性：可以处理大型图的最短路径计算
- 它如何影响系统稳定性：可以处理各种图结构，包括有负权边的图

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异：工业级实现可能会使用更高效的数据结构和算法
"""

from collections import defaultdict, heapq

class Graph:
    """
    图的实现
    
    特性:
    - 使用邻接表表示图
    - 支持添加带权边
    - 支持计算最短路径
    """
    
    def __init__(self, directed=True):
        """
        初始化图
        
        参数:
        - directed: 是否为有向图，默认为True
        """
        self.graph = defaultdict(list)  # 邻接表
        self.directed = directed
    
    def add_edge(self, u, v, weight):
        """
        添加一条带权边
        
        参数:
        - u: 边的起点
        - v: 边的终点
        - weight: 边的权重
        """
        self.graph[u].append((v, weight))
        # 如果是无向图，添加反向边
        if not self.directed:
            self.graph[v].append((u, weight))
    
    def dijkstra(self, start):
        """
        使用Dijkstra算法计算从起点到所有其他顶点的最短路径
        
        参数:
        - start: 起点
        
        返回:
        - dict: 从起点到每个顶点的最短距离
        """
        # 初始化距离字典，所有顶点的距离初始化为无穷大
        distances = {node: float('infinity') for node in self.graph}
        # 起点的距离为0
        distances[start] = 0
        # 使用优先队列来选择当前距离最小的顶点
        priority_queue = [(0, start)]
        
        while priority_queue:
            # 取出当前距离最小的顶点
            current_distance, current_node = heapq.heappop(priority_queue)
            
            # 如果当前距离大于已知距离，跳过
            if current_distance > distances[current_node]:
                continue
            
            # 遍历当前顶点的所有邻接顶点
            for neighbor, weight in self.graph[current_node]:
                # 计算从起点到邻接顶点的新距离
                new_distance = current_distance + weight
                # 如果新距离小于已知距离，更新距离并加入优先队列
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    heapq.heappush(priority_queue, (new_distance, neighbor))
        
        return distances
    
    def bellman_ford(self, start):
        """
        使用Bellman-Ford算法计算从起点到所有其他顶点的最短路径
        可以处理负权边，但不能处理负权环
        
        参数:
        - start: 起点
        
        返回:
        - dict: 从起点到每个顶点的最短距离
        - bool: 是否存在负权环
        """
        # 初始化距离字典，所有顶点的距离初始化为无穷大
        distances = {node: float('infinity') for node in self.graph}
        # 起点的距离为0
        distances[start] = 0
        
        # 进行V-1次松弛操作
        for _ in range(len(self.graph) - 1):
            updated = False
            for node in self.graph:
                for neighbor, weight in self.graph[node]:
                    # 计算从起点到邻接顶点的新距离
                    if distances[node] != float('infinity') and distances[node] + weight < distances[neighbor]:
                        distances[neighbor] = distances[node] + weight
                        updated = True
            # 如果没有更新，提前结束
            if not updated:
                break
        
        # 检测是否存在负权环
        has_negative_cycle = False
        for node in self.graph:
            for neighbor, weight in self.graph[node]:
                if distances[node] != float('infinity') and distances[node] + weight < distances[neighbor]:
                    has_negative_cycle = True
                    break
            if has_negative_cycle:
                break
        
        return distances, has_negative_cycle
    
    def floyd_warshall(self):
        """
        使用Floyd-Warshall算法计算所有顶点对之间的最短路径
        
        返回:
        - dict: 所有顶点对之间的最短距离
        """
        # 初始化距离矩阵
        nodes = list(self.graph.keys())
        distance = {}
        for u in nodes:
            distance[u] = {v: float('infinity') for v in nodes}
            distance[u][u] = 0
            for neighbor, weight in self.graph[u]:
                distance[u][neighbor] = weight
        
        # 进行三重循环，更新距离矩阵
        for k in nodes:
            for i in nodes:
                for j in nodes:
                    if distance[i][k] + distance[k][j] < distance[i][j]:
                        distance[i][j] = distance[i][k] + distance[k][j]
        
        return distance


# 错误示例
def buggy_shortest_path(graph, start):
    """
    有问题的最短路径实现
    
    问题:
    1. 没有考虑权重
    2. 实现逻辑错误
    3. 只能处理无权图
    """
    # 简单的BFS实现，没有考虑权重
    from collections import deque
    
    distances = {node: float('infinity') for node in graph}
    distances[start] = 0
    queue = deque([start])
    
    while queue:
        current = queue.popleft()
        for neighbor, _ in graph[current]:
            if distances[neighbor] == float('infinity'):
                distances[neighbor] = distances[current] + 1  # 错误：固定步长，没有考虑权重
                queue.append(neighbor)
    
    return distances


# 示例运行
if __name__ == "__main__":
    print("=== 最短路径算法示例 ===")
    
    # 创建一个有向带权图
    g = Graph(directed=True)
    g.add_edge('A', 'B', 4)
    g.add_edge('A', 'C', 2)
    g.add_edge('B', 'C', 1)
    g.add_edge('B', 'D', 5)
    g.add_edge('C', 'D', 8)
    g.add_edge('C', 'E', 10)
    g.add_edge('D', 'E', 2)
    g.add_edge('D', 'F', 6)
    g.add_edge('E', 'F', 3)
    
    print("图的邻接表:")
    for node, edges in g.graph.items():
        print(f"{node}: {edges}")
    
    print("\n=== Dijkstra算法 ===")
    start_node = 'A'
    distances = g.dijkstra(start_node)
    print(f"从 {start_node} 出发到各顶点的最短距离:")
    for node, distance in distances.items():
        print(f"{node}: {distance}")
    
    print("\n=== Bellman-Ford算法 ===")
    distances_bf, has_negative_cycle = g.bellman_ford(start_node)
    print(f"从 {start_node} 出发到各顶点的最短距离:")
    for node, distance in distances_bf.items():
        print(f"{node}: {distance}")
    print(f"是否存在负权环: {has_negative_cycle}")
    
    print("\n=== Floyd-Warshall算法 ===")
    all_pairs = g.floyd_warshall()
    print("所有顶点对之间的最短距离:")
    for u in all_pairs:
        for v in all_pairs[u]:
            print(f"{u} -> {v}: {all_pairs[u][v]}")
    
    # 创建一个包含负权边的图
    print("\n=== 包含负权边的图 ===")
    g_negative = Graph(directed=True)
    g_negative.add_edge('A', 'B', 1)
    g_negative.add_edge('B', 'C', -3)
    g_negative.add_edge('C', 'A', 1)
    g_negative.add_edge('C', 'D', 2)
    
    print("图的邻接表:")
    for node, edges in g_negative.graph.items():
        print(f"{node}: {edges}")
    
    print("\n使用Bellman-Ford算法检测负权环:")
    distances_neg, has_negative_cycle = g_negative.bellman_ford('A')
    print(f"从 'A' 出发到各顶点的最短距离:")
    for node, distance in distances_neg.items():
        print(f"{node}: {distance}")
    print(f"是否存在负权环: {has_negative_cycle}")


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    
    # 测试不同大小的图
    sizes = [100, 500, 1000]
    
    for size in sizes:
        print(f"\n测试大小为 {size} 的图:")
        
        # 创建一个链式图：0 → 1 → 2 → ... → size-1
        g = Graph(directed=True)
        for i in range(size-1):
            g.add_edge(i, i+1, 1)
        
        # 测试Dijkstra算法
        start_time = time.time()
        distances = g.dijkstra(0)
        dijkstra_time = time.time() - start_time
        print(f"Dijkstra算法耗时: {dijkstra_time:.4f} 秒")
        
        # 测试Bellman-Ford算法
        start_time = time.time()
        distances_bf, _ = g.bellman_ford(0)
        bellman_ford_time = time.time() - start_time
        print(f"Bellman-Ford算法耗时: {bellman_ford_time:.4f} 秒")
        
        # 对于较小的图，测试Floyd-Warshall算法
        if size <= 500:
            start_time = time.time()
            all_pairs = g.floyd_warshall()
            floyd_warshall_time = time.time() - start_time
            print(f"Floyd-Warshall算法耗时: {floyd_warshall_time:.4f} 秒")


# 架构视角总结
"""
最短路径算法在系统架构中的应用：

1. 导航系统：
   - 计算从起点到终点的最短路径
   - 考虑交通状况、道路限制等因素

2. 网络路由：
   - 计算数据包的最佳传输路径
   - 考虑网络延迟、带宽等因素

3. 物流系统：
   - 优化运输路线，减少运输成本
   - 考虑距离、时间、燃油成本等因素

4. 社交网络：
   - 计算人与人之间的最短关系路径
   - 发现社交网络中的关键节点

5. 游戏开发：
   - 计算游戏角色的移动路径
   - 考虑地形、障碍物等因素

设计考虑因素：
- 算法选择：根据图的特性选择合适的最短路径算法
- 性能优化：对于大型图，需要选择高效的算法和数据结构
- 实时性：在动态图中，需要实时更新最短路径
- 可扩展性：算法需要能够处理不断增长的图
- 准确性：确保计算结果的准确性
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是最短路径算法？常见的最短路径算法有哪些？
2. Dijkstra算法的工作原理是什么？它适用于什么场景？
3. Bellman-Ford算法的工作原理是什么？它与Dijkstra算法有什么区别？
4. Floyd-Warshall算法的工作原理是什么？它适用于什么场景？
5. 如何处理负权边？
6. 如何检测负权环？
7. 最短路径算法的时间复杂度是多少？
8. 如何优化最短路径算法的性能？
9. 最短路径算法在系统设计中的应用场景有哪些？
10. 如何处理大型图的最短路径计算？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习A*算法，它是一种启发式搜索算法，在导航系统中广泛应用
2. 了解SPFA算法，它是Bellman-Ford算法的优化版本
3. 研究如何在分布式系统中计算最短路径
4. 学习如何处理动态图的最短路径计算
5. 了解最短路径算法在机器学习中的应用
6. 研究如何并行化最短路径算法
7. 学习最短路径算法在网络流中的应用
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
