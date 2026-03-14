"""
文件名: 02_cycle_detection.py
主题: 环检测（Cycle Detection）

学习目标:
1. 理解环检测的概念和工作原理
2. 掌握环检测的实现方法
3. 理解环检测在系统设计中的应用

核心概念详解:
- 环：图中从一个顶点出发，经过若干条边后又回到该顶点的路径
- 环检测：判断图中是否存在环的过程
- 有向图：边有方向的图
- 无向图：边无方向的图

相关概念:
- 拓扑排序：可以用于检测有向图中的环
- 深度优先搜索（DFS）：可以用于检测图中的环
- 并查集：可以用于检测无向图中的环
- 强连通分量：有向图中相互可达的顶点集合

复杂度分析:
- 时间复杂度：
  - DFS方法：O(V + E)，其中V是顶点数，E是边数
  - 并查集方法：O(E α(V))，其中α是阿克曼函数的反函数，近似于常数
- 空间复杂度：O(V)
- 最坏情况：与平均情况相同，均为O(V + E)

工程意义:
- 在任务调度系统中检测循环依赖
- 在编译系统中检测循环引用
- 在网络路由中检测路由环路
- 在数据库事务中检测死锁

架构关联:
- 它如何影响系统性能：环检测可以避免系统进入无限循环
- 它如何影响系统扩展性：可以处理大型图的环检测
- 它如何影响系统稳定性：可以防止系统因循环依赖而崩溃

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异：工业级实现可能会使用更高效的算法和数据结构
"""

from collections import defaultdict, deque

class Graph:
    """
    图的实现
    
    特性:
    - 使用邻接表表示图
    - 支持添加边
    - 支持环检测
    - 支持有向图和无向图
    """
    
    def __init__(self, directed=True):
        """
        初始化图
        
        参数:
        - directed: 是否为有向图，默认为True
        """
        self.graph = defaultdict(list)  # 邻接表
        self.directed = directed
    
    def add_edge(self, u, v):
        """
        添加一条边
        
        参数:
        - u: 边的起点
        - v: 边的终点
        """
        self.graph[u].append(v)
        # 如果是无向图，添加反向边
        if not self.directed:
            self.graph[v].append(u)
    
    def has_cycle_dfs(self):
        """
        使用DFS检测图中是否存在环
        
        返回:
        - bool: 存在环返回True，否则返回False
        """
        # 标记顶点的状态：0-未访问，1-正在访问，2-已访问
        visited = defaultdict(int)
        has_cycle = [False]  # 使用列表作为引用传递
        
        def dfs(node):
            # 如果正在访问，说明存在环
            if visited[node] == 1:
                has_cycle[0] = True
                return
            # 如果已访问，直接返回
            if visited[node] == 2:
                return
            
            # 标记为正在访问
            visited[node] = 1
            
            # 遍历所有邻接顶点
            for neighbor in self.graph[node]:
                dfs(neighbor)
                # 如果发现环，立即返回
                if has_cycle[0]:
                    return
            
            # 标记为已访问
            visited[node] = 2
        
        # 对所有未访问的顶点进行DFS
        for node in self.graph:
            if visited[node] == 0:
                dfs(node)
                # 如果发现环，立即返回
                if has_cycle[0]:
                    return True
        
        return False
    
    def has_cycle_kahn(self):
        """
        使用Kahn算法检测有向图中是否存在环
        
        返回:
        - bool: 存在环返回True，否则返回False
        """
        if not self.directed:
            raise ValueError("Kahn算法仅适用于有向图")
        
        # 计算每个顶点的入度
        in_degree = defaultdict(int)
        for node in self.graph:
            if node not in in_degree:
                in_degree[node] = 0
            for neighbor in self.graph[node]:
                in_degree[neighbor] += 1
        
        # 初始化队列，将所有入度为0的顶点加入队列
        queue = deque([node for node in in_degree if in_degree[node] == 0])
        processed_nodes = 0
        
        while queue:
            # 取出一个入度为0的顶点
            node = queue.popleft()
            processed_nodes += 1
            
            # 遍历该顶点的所有邻接顶点
            for neighbor in self.graph[node]:
                # 减少邻接顶点的入度
                in_degree[neighbor] -= 1
                # 如果邻接顶点的入度变为0，加入队列
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        # 如果处理的顶点数少于总顶点数，说明存在环
        return processed_nodes != len(in_degree)


class UnionFind:
    """
    并查集实现
    
    特性:
    - 支持查找操作
    - 支持合并操作
    - 用于检测无向图中的环
    """
    
    def __init__(self):
        """
        初始化并查集
        """
        self.parent = {}
    
    def find(self, node):
        """
        查找节点的根节点
        
        参数:
        - node: 要查找的节点
        
        返回:
        - 节点的根节点
        """
        if node not in self.parent:
            self.parent[node] = node
        # 路径压缩
        if self.parent[node] != node:
            self.parent[node] = self.find(self.parent[node])
        return self.parent[node]
    
    def union(self, u, v):
        """
        合并两个节点所在的集合
        
        参数:
        - u: 第一个节点
        - v: 第二个节点
        
        返回:
        - bool: 如果两个节点已经在同一集合中，返回True（存在环），否则返回False
        """
        root_u = self.find(u)
        root_v = self.find(v)
        
        if root_u == root_v:
            return True  # 存在环
        
        # 按秩合并（这里简化处理，直接将u的根指向v的根）
        self.parent[root_u] = root_v
        return False


def has_cycle_undirected(edges):
    """
    使用并查集检测无向图中的环
    
    参数:
    - edges: 边的列表，每个元素是一个元组(u, v)
    
    返回:
    - bool: 存在环返回True，否则返回False
    """
    uf = UnionFind()
    
    for u, v in edges:
        if uf.union(u, v):
            return True
    
    return False


# 错误示例
def buggy_cycle_detection(graph):
    """
    有问题的环检测实现
    
    问题:
    1. 没有正确处理顶点的访问状态
    2. 没有考虑所有顶点
    3. 实现逻辑错误
    """
    visited = set()
    
    def dfs(node, parent):
        if node in visited:
            return True  # 错误：简单判断是否访问过，会误判环
        
        visited.add(node)
        for neighbor in graph.get(node, []):
            if neighbor != parent:
                if dfs(neighbor, node):
                    return True
        
        return False
    
    # 只处理了部分顶点
    for node in list(graph.keys())[:2]:
        if node not in visited:
            if dfs(node, None):
                return True
    
    return False


# 示例运行
if __name__ == "__main__":
    print("=== 有向图环检测示例 ===")
    
    # 创建一个有环的有向图
    directed_graph_with_cycle = Graph(directed=True)
    directed_graph_with_cycle.add_edge('A', 'B')
    directed_graph_with_cycle.add_edge('B', 'C')
    directed_graph_with_cycle.add_edge('C', 'A')  # 形成环
    
    print("有向图（有环）:")
    print(f"使用DFS检测环: {directed_graph_with_cycle.has_cycle_dfs()}")
    print(f"使用Kahn算法检测环: {directed_graph_with_cycle.has_cycle_kahn()}")
    
    # 创建一个无环的有向图
    directed_graph_no_cycle = Graph(directed=True)
    directed_graph_no_cycle.add_edge('A', 'B')
    directed_graph_no_cycle.add_edge('B', 'C')
    directed_graph_no_cycle.add_edge('C', 'D')
    
    print("\n有向图（无环）:")
    print(f"使用DFS检测环: {directed_graph_no_cycle.has_cycle_dfs()}")
    print(f"使用Kahn算法检测环: {directed_graph_no_cycle.has_cycle_kahn()}")
    
    print("\n=== 无向图环检测示例 ===")
    
    # 创建一个有环的无向图
    undirected_graph_with_cycle = Graph(directed=False)
    undirected_graph_with_cycle.add_edge('A', 'B')
    undirected_graph_with_cycle.add_edge('B', 'C')
    undirected_graph_with_cycle.add_edge('C', 'A')  # 形成环
    
    print("无向图（有环）:")
    print(f"使用DFS检测环: {undirected_graph_with_cycle.has_cycle_dfs()}")
    
    # 使用并查集检测无向图中的环
    edges_with_cycle = [('A', 'B'), ('B', 'C'), ('C', 'A')]
    print(f"使用并查集检测环: {has_cycle_undirected(edges_with_cycle)}")
    
    # 创建一个无环的无向图
    undirected_graph_no_cycle = Graph(directed=False)
    undirected_graph_no_cycle.add_edge('A', 'B')
    undirected_graph_no_cycle.add_edge('B', 'C')
    undirected_graph_no_cycle.add_edge('C', 'D')
    
    print("\n无向图（无环）:")
    print(f"使用DFS检测环: {undirected_graph_no_cycle.has_cycle_dfs()}")
    
    # 使用并查集检测无向图中的环
    edges_no_cycle = [('A', 'B'), ('B', 'C'), ('C', 'D')]
    print(f"使用并查集检测环: {has_cycle_undirected(edges_no_cycle)}")
    
    # 示例：任务依赖中的循环依赖检测
    print("\n=== 任务依赖中的循环依赖检测 ===")
    tasks = Graph(directed=True)
    # 任务依赖关系：task1 → task2 → task3 → task1（循环依赖）
    tasks.add_edge('task1', 'task2')
    tasks.add_edge('task2', 'task3')
    tasks.add_edge('task3', 'task1')  # 形成循环依赖
    
    print("任务依赖关系:")
    for task, dependencies in tasks.graph.items():
        print(f"{task} 依赖于 {dependencies}")
    
    print(f"\n是否存在循环依赖: {tasks.has_cycle_dfs()}")


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    
    # 测试不同大小的图
    sizes = [1000, 5000, 10000]
    
    for size in sizes:
        print(f"\n测试大小为 {size} 的图:")
        
        # 测试有向图（无环）
        directed_graph = Graph(directed=True)
        for i in range(size-1):
            directed_graph.add_edge(i, i+1)
        
        start_time = time.time()
        has_cycle = directed_graph.has_cycle_dfs()
        dfs_time = time.time() - start_time
        print(f"有向图DFS检测环耗时: {dfs_time:.4f} 秒，结果: {has_cycle}")
        
        start_time = time.time()
        has_cycle = directed_graph.has_cycle_kahn()
        kahn_time = time.time() - start_time
        print(f"有向图Kahn算法检测环耗时: {kahn_time:.4f} 秒，结果: {has_cycle}")
        
        # 测试无向图（无环）
        edges = []
        for i in range(size-1):
            edges.append((i, i+1))
        
        start_time = time.time()
        has_cycle = has_cycle_undirected(edges)
        uf_time = time.time() - start_time
        print(f"无向图并查集检测环耗时: {uf_time:.4f} 秒，结果: {has_cycle}")


# 架构视角总结
"""
环检测在系统架构中的应用：

1. 任务调度系统：
   - 检测任务间的循环依赖，避免任务执行时陷入死循环
   - 确保任务调度的正确性和可靠性

2. 编译系统：
   - 检测源文件间的循环引用，避免编译错误
   - 提高编译效率和可靠性

3. 网络系统：
   - 检测路由环路，避免数据包在网络中无限循环
   - 提高网络传输效率和可靠性

4. 数据库系统：
   - 检测事务中的死锁，避免事务执行时陷入死锁
   - 提高数据库系统的并发性能

5. 依赖注入容器：
   - 检测服务间的循环依赖，避免容器初始化失败
   - 确保系统启动的可靠性

设计考虑因素：
- 算法选择：根据图的类型和大小选择合适的环检测算法
- 性能优化：对于大型图，需要选择高效的环检测算法
- 实时性：在动态图中，需要实时检测环的形成
- 可扩展性：环检测算法需要能够处理不断增长的图
- 准确性：确保环检测的准确性，避免误判或漏判
"""

# 面试问法
"""
面试中可能的问题：

1. 如何检测有向图中的环？
2. 如何检测无向图中的环？
3. DFS和Kahn算法检测环的区别是什么？
4. 并查集如何用于检测无向图中的环？
5. 环检测的时间复杂度是多少？
6. 如何处理大型图的环检测？
7. 环检测在系统设计中的应用场景有哪些？
8. 如何避免循环依赖？
9. 循环依赖会对系统造成什么影响？
10. 如何优化环检测的性能？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习如何在分布式系统中检测环
2. 了解环检测在区块链中的应用
3. 研究如何处理动态图中的环检测
4. 学习如何利用环检测优化系统性能
5. 了解环检测在社交网络中的应用
6. 研究如何并行化环检测算法
7. 学习环检测在机器学习中的应用
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
