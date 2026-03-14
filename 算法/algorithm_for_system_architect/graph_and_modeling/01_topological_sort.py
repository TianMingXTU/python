"""
文件名: 01_topological_sort.py
主题: 拓扑排序（Topological Sort）

学习目标:
1. 理解拓扑排序的概念和工作原理
2. 掌握拓扑排序的实现方法
3. 理解拓扑排序在系统设计中的应用

核心概念详解:
- 拓扑排序：一种对有向无环图(DAG)的顶点进行排序的算法，使得对于每条有向边u→v，顶点u在排序结果中都出现在顶点v之前
- 有向无环图(DAG)：一种没有环的有向图
- 入度：一个顶点的入度是指向该顶点的边的数量
- 出度：一个顶点的出度是从该顶点出发的边的数量

相关概念:
- 依赖关系：拓扑排序常用于解决依赖关系问题
- 环检测：拓扑排序可以检测图中是否存在环
- 任务调度：拓扑排序可以用于任务调度，确定任务的执行顺序
- 课程安排：拓扑排序可以用于课程安排，确定课程的学习顺序

复杂度分析:
- 时间复杂度：O(V + E)，其中V是顶点数，E是边数
- 空间复杂度：O(V + E)
- 最坏情况：与平均情况相同，均为O(V + E)

工程意义:
- 在任务调度系统中用于确定任务的执行顺序
- 在编译系统中用于确定依赖关系
- 在包管理系统中用于确定包的安装顺序
- 在工作流系统中用于确定工作流的执行顺序

架构关联:
- 它如何影响系统性能：高效的拓扑排序可以优化任务执行顺序，提高系统吞吐量
- 它如何影响系统扩展性：可以处理大型依赖图，支持系统的模块化设计
- 它如何影响系统稳定性：可以检测循环依赖，避免系统死锁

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
    - 支持拓扑排序
    - 支持环检测
    """
    
    def __init__(self):
        """
        初始化图
        """
        self.graph = defaultdict(list)  # 邻接表
        self.in_degree = defaultdict(int)  # 每个顶点的入度
    
    def add_edge(self, u, v):
        """
        添加一条有向边u→v
        
        参数:
        - u: 边的起点
        - v: 边的终点
        """
        self.graph[u].append(v)
        # 更新入度
        self.in_degree[v] += 1
        # 确保起点的入度也在字典中
        if u not in self.in_degree:
            self.in_degree[u] = 0
    
    def topological_sort_kahn(self):
        """
        使用Kahn算法进行拓扑排序
        
        返回:
        - 拓扑排序结果列表，如果图中存在环则返回空列表
        """
        # 初始化入度表的副本
        in_degree_copy = self.in_degree.copy()
        # 初始化队列，将所有入度为0的顶点加入队列
        queue = deque([node for node in in_degree_copy if in_degree_copy[node] == 0])
        
        result = []
        
        while queue:
            # 取出一个入度为0的顶点
            node = queue.popleft()
            result.append(node)
            
            # 遍历该顶点的所有邻接顶点
            for neighbor in self.graph[node]:
                # 减少邻接顶点的入度
                in_degree_copy[neighbor] -= 1
                # 如果邻接顶点的入度变为0，加入队列
                if in_degree_copy[neighbor] == 0:
                    queue.append(neighbor)
        
        # 检查是否所有顶点都被处理
        if len(result) != len(self.in_degree):
            # 存在环
            return []
        
        return result
    
    def topological_sort_dfs(self):
        """
        使用DFS进行拓扑排序
        
        返回:
        - 拓扑排序结果列表，如果图中存在环则返回空列表
        """
        # 标记顶点的状态：0-未访问，1-正在访问，2-已访问
        visited = defaultdict(int)
        result = []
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
            # 将顶点添加到结果中
            result.append(node)
        
        # 对所有未访问的顶点进行DFS
        for node in self.in_degree:
            if visited[node] == 0:
                dfs(node)
                # 如果发现环，立即返回空列表
                if has_cycle[0]:
                    return []
        
        # DFS的结果是逆序的，需要反转
        result.reverse()
        return result
    
    def has_cycle(self):
        """
        检测图中是否存在环
        
        返回:
        - bool: 存在环返回True，否则返回False
        """
        # 使用拓扑排序判断是否存在环
        return len(self.topological_sort_kahn()) == 0


# 错误示例
def buggy_topological_sort(graph):
    """
    有问题的拓扑排序实现
    
    问题:
    1. 没有正确处理环的情况
    2. 没有考虑所有顶点
    3. 实现逻辑错误
    """
    result = []
    visited = set()
    
    def dfs(node):
        if node in visited:
            return
        visited.add(node)
        for neighbor in graph.get(node, []):
            dfs(neighbor)
        result.append(node)
    
    # 只处理了部分顶点
    for node in list(graph.keys())[:2]:
        if node not in visited:
            dfs(node)
    
    result.reverse()
    return result


# 示例运行
if __name__ == "__main__":
    print("=== 拓扑排序示例 ===")
    
    # 创建一个有向无环图
    g = Graph()
    g.add_edge('A', 'B')
    g.add_edge('A', 'C')
    g.add_edge('B', 'D')
    g.add_edge('C', 'D')
    g.add_edge('D', 'E')
    
    print("图的邻接表:")
    for node, neighbors in g.graph.items():
        print(f"{node}: {neighbors}")
    
    print("\n使用Kahn算法进行拓扑排序:")
    result_kahn = g.topological_sort_kahn()
    print(f"结果: {result_kahn}")
    
    print("\n使用DFS进行拓扑排序:")
    result_dfs = g.topological_sort_dfs()
    print(f"结果: {result_dfs}")
    
    print("\n检测图中是否存在环:")
    print(f"存在环: {g.has_cycle()}")
    
    # 创建一个有环的图
    g_with_cycle = Graph()
    g_with_cycle.add_edge('A', 'B')
    g_with_cycle.add_edge('B', 'C')
    g_with_cycle.add_edge('C', 'A')  # 形成环
    
    print("\n=== 有环图的示例 ===")
    print("使用Kahn算法进行拓扑排序:")
    result_kahn_cycle = g_with_cycle.topological_sort_kahn()
    print(f"结果: {result_kahn_cycle}")
    
    print("使用DFS进行拓扑排序:")
    result_dfs_cycle = g_with_cycle.topological_sort_dfs()
    print(f"结果: {result_dfs_cycle}")
    
    print("检测图中是否存在环:")
    print(f"存在环: {g_with_cycle.has_cycle()}")
    
    # 示例：任务调度
    print("\n=== 任务调度示例 ===")
    tasks = Graph()
    # 任务依赖关系：task1 → task2 → task3, task1 → task4
    tasks.add_edge('task1', 'task2')
    tasks.add_edge('task2', 'task3')
    tasks.add_edge('task1', 'task4')
    
    print("任务依赖关系:")
    for task, dependencies in tasks.graph.items():
        print(f"{task} 必须在 {dependencies} 之前执行")
    
    print("\n任务执行顺序:")
    schedule = tasks.topological_sort_kahn()
    for i, task in enumerate(schedule):
        print(f"第 {i+1} 步: {task}")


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
        
        g = Graph()
        # 创建一个链式图：0 → 1 → 2 → ... → size-1
        for i in range(size-1):
            g.add_edge(i, i+1)
        
        # 测试Kahn算法
        start_time = time.time()
        result_kahn = g.topological_sort_kahn()
        kahn_time = time.time() - start_time
        print(f"Kahn算法耗时: {kahn_time:.4f} 秒")
        
        # 测试DFS算法
        start_time = time.time()
        result_dfs = g.topological_sort_dfs()
        dfs_time = time.time() - start_time
        print(f"DFS算法耗时: {dfs_time:.4f} 秒")


# 架构视角总结
"""
拓扑排序在系统架构中的应用：

1. 任务调度系统：
   - 确定任务的执行顺序，解决任务间的依赖关系
   - 避免任务执行顺序错误导致的系统故障

2. 编译系统：
   - 确定源文件的编译顺序，处理文件间的依赖关系
   - 优化编译过程，提高编译效率

3. 包管理系统：
   - 确定包的安装顺序，处理包间的依赖关系
   - 检测包的循环依赖，避免安装失败

4. 工作流系统：
   - 确定工作流的执行顺序，处理步骤间的依赖关系
   - 优化工作流执行，提高系统效率

5. 依赖注入容器：
   - 确定服务的初始化顺序，处理服务间的依赖关系
   - 避免服务初始化顺序错误导致的系统启动失败

设计考虑因素：
- 图的表示方式：邻接表或邻接矩阵的选择
- 算法选择：Kahn算法或DFS的选择
- 环检测：如何处理循环依赖
- 性能优化：如何处理大型图
- 并行处理：如何利用并行计算提高拓扑排序的效率
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是拓扑排序？它的应用场景有哪些？
2. 拓扑排序的实现方法有哪些？
3. 如何检测图中是否存在环？
4. Kahn算法和DFS算法实现拓扑排序的区别是什么？
5. 拓扑排序的时间复杂度是多少？
6. 如何处理大型图的拓扑排序？
7. 拓扑排序在任务调度中的应用是什么？
8. 如何处理循环依赖问题？
9. 拓扑排序在编译系统中的作用是什么？
10. 如何优化拓扑排序的性能？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习如何在分布式系统中进行拓扑排序
2. 了解拓扑排序在数据库事务中的应用
3. 研究如何利用拓扑排序优化系统性能
4. 学习如何处理动态图的拓扑排序
5. 了解拓扑排序在网络路由中的应用
6. 研究如何并行化拓扑排序算法
7. 学习拓扑排序在机器学习中的应用
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
