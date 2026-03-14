"""
文件名: 08_graph_basics.py
主题: 图的基础

学习目标:
1. 理解图的基本概念和特性
2. 掌握图的表示方法
3. 掌握图的遍历算法
4. 理解图在系统设计中的应用
5. 掌握图的基本算法

核心概念详解:
- 图：由顶点（Vertices）和边（Edges）组成的非线性数据结构
- 顶点：图中的节点
- 边：连接两个顶点的线
- 有向图：边有方向的图
- 无向图：边无方向的图
- 权重：边的数值属性
- 路径：从一个顶点到另一个顶点的顶点序列
- 环：起点和终点相同的路径

相关概念:
- 邻接表：使用链表或数组表示图的一种方法
- 邻接矩阵：使用二维数组表示图的一种方法
- 度：顶点的边数
- 入度：有向图中指向该顶点的边数
- 出度：有向图中从该顶点出发的边数
- 连通图：任意两个顶点之间都有路径的图
- 强连通图：有向图中任意两个顶点之间都有双向路径

复杂度分析:
- 邻接表存储：
  - 空间复杂度：O(V + E)
  - 遍历时间复杂度：O(V + E)
- 邻接矩阵存储：
  - 空间复杂度：O(V²)
  - 遍历时间复杂度：O(V²)

工程意义:
- 图在社交网络、路由算法、推荐系统等场景中广泛应用
- 图是许多复杂系统的基础模型
- 图算法在系统设计中起着重要作用

架构关联:
- 图在网络拓扑中用于表示网络结构
- 图在依赖关系分析中用于表示组件之间的依赖
- 架构师需要理解图的工作原理以设计复杂系统

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中，需要根据具体场景选择合适的图表示方法
"""

# 图的基础

## 什么是图？

图是一种非线性数据结构，它由顶点（Vertices）和边（Edges）组成。图的特点是：

1. **非线性**：图中的顶点之间可以有任意的连接关系
2. **灵活性**：可以表示复杂的关系网络
3. **多样性**：可以是有向的或无向的，边可以有权重

## 图的表示方法

### 1. 邻接表

邻接表是一种使用链表或数组来表示图的方法，每个顶点对应一个列表，存储与该顶点相邻的顶点。

### 2. 邻接矩阵

邻接矩阵是一种使用二维数组来表示图的方法，数组的行和列都对应图的顶点，数组元素表示两个顶点之间是否有边。

## 图的实现

### 邻接表实现

```python
class Graph:
    def __init__(self, directed=False):
        """
        初始化图
        directed: 是否为有向图
        """
        self.adj_list = {}
        self.directed = directed
    
    def add_vertex(self, vertex):
        """
        添加顶点
        时间复杂度：O(1)
        """
        if vertex not in self.adj_list:
            self.adj_list[vertex] = []
    
    def add_edge(self, vertex1, vertex2, weight=None):
        """
        添加边
        时间复杂度：O(1)
        """
        # 添加顶点（如果不存在）
        self.add_vertex(vertex1)
        self.add_vertex(vertex2)
        
        # 添加边
        self.adj_list[vertex1].append((vertex2, weight))
        
        # 如果是无向图，添加反向边
        if not self.directed:
            self.adj_list[vertex2].append((vertex1, weight))
    
    def remove_vertex(self, vertex):
        """
        删除顶点
        时间复杂度：O(V + E)
        """
        if vertex in self.adj_list:
            # 删除与该顶点相关的所有边
            for v in self.adj_list:
                self.adj_list[v] = [(neighbor, weight) for neighbor, weight in self.adj_list[v] if neighbor != vertex]
            # 删除顶点
            del self.adj_list[vertex]
    
    def remove_edge(self, vertex1, vertex2):
        """
        删除边
        时间复杂度：O(E)
        """
        if vertex1 in self.adj_list:
            self.adj_list[vertex1] = [(neighbor, weight) for neighbor, weight in self.adj_list[vertex1] if neighbor != vertex2]
        
        if not self.directed and vertex2 in self.adj_list:
            self.adj_list[vertex2] = [(neighbor, weight) for neighbor, weight in self.adj_list[vertex2] if neighbor != vertex1]
    
    def get_vertices(self):
        """
        获取所有顶点
        时间复杂度：O(1)
        """
        return list(self.adj_list.keys())
    
    def get_edges(self):
        """
        获取所有边
        时间复杂度：O(E)
        """
        edges = []
        for vertex in self.adj_list:
            for neighbor, weight in self.adj_list[vertex]:
                if self.directed:
                    edges.append((vertex, neighbor, weight))
                else:
                    # 避免重复添加无向边
                    if (neighbor, vertex, weight) not in edges:
                        edges.append((vertex, neighbor, weight))
        return edges
    
    def __str__(self):
        """
        返回图的字符串表示
        """
        result = []
        for vertex in self.adj_list:
            neighbors = []
            for neighbor, weight in self.adj_list[vertex]:
                if weight:
                    neighbors.append(f"{neighbor}({weight})")
                else:
                    neighbors.append(str(neighbor))
            result.append(f"{vertex}: {', '.join(neighbors)}")
        return "\n".join(result)
```

### 邻接矩阵实现

```python
class GraphMatrix:
    def __init__(self, vertices=None, directed=False):
        """
        初始化图
        vertices: 顶点列表
        directed: 是否为有向图
        """
        self.vertices = vertices if vertices else []
        self.vertex_to_index = {vertex: i for i, vertex in enumerate(self.vertices)}
        self.size = len(self.vertices)
        self.directed = directed
        # 初始化邻接矩阵
        self.matrix = [[None] * self.size for _ in range(self.size)]
    
    def add_vertex(self, vertex):
        """
        添加顶点
        时间复杂度：O(V²)
        """
        if vertex not in self.vertex_to_index:
            # 扩展邻接矩阵
            for row in self.matrix:
                row.append(None)
            self.matrix.append([None] * (self.size + 1))
            # 更新顶点映射
            self.vertex_to_index[vertex] = self.size
            self.vertices.append(vertex)
            self.size += 1
    
    def add_edge(self, vertex1, vertex2, weight=None):
        """
        添加边
        时间复杂度：O(1)
        """
        # 添加顶点（如果不存在）
        self.add_vertex(vertex1)
        self.add_vertex(vertex2)
        
        # 添加边
        i = self.vertex_to_index[vertex1]
        j = self.vertex_to_index[vertex2]
        self.matrix[i][j] = weight
        
        # 如果是无向图，添加反向边
        if not self.directed:
            self.matrix[j][i] = weight
    
    def remove_vertex(self, vertex):
        """
        删除顶点
        时间复杂度：O(V²)
        """
        if vertex in self.vertex_to_index:
            index = self.vertex_to_index[vertex]
            # 删除对应行和列
            self.matrix.pop(index)
            for row in self.matrix:
                row.pop(index)
            # 更新顶点映射
            self.vertices.remove(vertex)
            self.vertex_to_index = {v: i for i, v in enumerate(self.vertices)}
            self.size -= 1
    
    def remove_edge(self, vertex1, vertex2):
        """
        删除边
        时间复杂度：O(1)
        """
        if vertex1 in self.vertex_to_index and vertex2 in self.vertex_to_index:
            i = self.vertex_to_index[vertex1]
            j = self.vertex_to_index[vertex2]
            self.matrix[i][j] = None
            
            if not self.directed:
                self.matrix[j][i] = None
    
    def get_vertices(self):
        """
        获取所有顶点
        时间复杂度：O(1)
        """
        return self.vertices
    
    def get_edges(self):
        """
        获取所有边
        时间复杂度：O(V²)
        """
        edges = []
        for i, vertex1 in enumerate(self.vertices):
            for j, vertex2 in enumerate(self.vertices):
                if self.matrix[i][j] is not None:
                    edges.append((vertex1, vertex2, self.matrix[i][j]))
        return edges
    
    def __str__(self):
        """
        返回图的字符串表示
        """
        result = ["  " + " ".join(map(str, self.vertices))]
        for i, vertex in enumerate(self.vertices):
            row = [str(vertex)]
            for j in range(self.size):
                if self.matrix[i][j] is not None:
                    row.append(str(self.matrix[i][j]))
                else:
                    row.append("-")
            result.append(" ".join(row))
        return "\n".join(result)
```

## 图的遍历算法

### 深度优先搜索（DFS）

```python
def dfs(graph, start, visited=None):
    """
    深度优先搜索
    时间复杂度：O(V + E)
    """
    if visited is None:
        visited = set()
    
    visited.add(start)
    print(start, end=" ")
    
    for neighbor, _ in graph.adj_list.get(start, []):
        if neighbor not in visited:
            dfs(graph, neighbor, visited)
    
    return visited
```

### 广度优先搜索（BFS）

```python
def bfs(graph, start):
    """
    广度优先搜索
    时间复杂度：O(V + E)
    """
    visited = set()
    queue = [start]
    visited.add(start)
    
    while queue:
        vertex = queue.pop(0)
        print(vertex, end=" ")
        
        for neighbor, _ in graph.adj_list.get(vertex, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    
    return visited
```

## 图的工程应用

### 应用场景

1. **社交网络**：表示用户之间的关系
2. **路由算法**：寻找网络中的最短路径
3. **推荐系统**：基于图的推荐算法
4. **依赖分析**：分析软件包之间的依赖关系
5. **网络拓扑**：表示网络设备之间的连接
6. **工作流管理**：表示任务之间的依赖关系

### 实际应用示例

#### 示例1：检测环

```python
def has_cycle(graph):
    """
    检测有向图是否有环
    
    时间复杂度：O(V + E)
    """
    visited = set()
    recursion_stack = set()
    
    def dfs_cycle(vertex):
        visited.add(vertex)
        recursion_stack.add(vertex)
        
        for neighbor, _ in graph.adj_list.get(vertex, []):
            if neighbor not in visited:
                if dfs_cycle(neighbor):
                    return True
            elif neighbor in recursion_stack:
                return True
        
        recursion_stack.remove(vertex)
        return False
    
    for vertex in graph.get_vertices():
        if vertex not in visited:
            if dfs_cycle(vertex):
                return True
    
    return False
```

#### 示例2：拓扑排序

```python
def topological_sort(graph):
    """
    拓扑排序
    
    时间复杂度：O(V + E)
    """
    # 计算每个顶点的入度
    in_degree = {vertex: 0 for vertex in graph.get_vertices()}
    for vertex in graph.get_vertices():
        for neighbor, _ in graph.adj_list.get(vertex, []):
            in_degree[neighbor] += 1
    
    # 将入度为0的顶点加入队列
    queue = [vertex for vertex in graph.get_vertices() if in_degree[vertex] == 0]
    result = []
    
    while queue:
        vertex = queue.pop(0)
        result.append(vertex)
        
        # 减少相邻顶点的入度
        for neighbor, _ in graph.adj_list.get(vertex, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    
    # 检查是否有环
    if len(result) != len(graph.get_vertices()):
        return None  # 有环
    
    return result
```

#### 示例3：最短路径（Dijkstra算法）

```python
def dijkstra(graph, start):
    """
    Dijkstra算法寻找最短路径
    
    时间复杂度：O((V + E) log V)
    """
    import heapq
    
    # 初始化距离字典
    distances = {vertex: float('infinity') for vertex in graph.get_vertices()}
    distances[start] = 0
    
    # 优先队列
    priority_queue = [(0, start)]
    
    while priority_queue:
        current_distance, current_vertex = heapq.heappop(priority_queue)
        
        # 如果当前距离大于已知距离，跳过
        if current_distance > distances[current_vertex]:
            continue
        
        # 遍历相邻顶点
        for neighbor, weight in graph.adj_list.get(current_vertex, []):
            distance = current_distance + (weight if weight else 1)
            
            # 如果找到更短的路径
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                heapq.heappush(priority_queue, (distance, neighbor))
    
    return distances
```

## 图与其他数据结构的对比

| 数据结构 | 表示方式 | 空间复杂度 | 适用场景 |
|---------|---------|-----------|----------|
| 邻接表 | 链表/数组 | O(V + E) | 稀疏图 |
| 邻接矩阵 | 二维数组 | O(V²) | 稠密图 |
| 树 | 层次结构 | O(V) | 层次关系 |
| 链表 | 线性结构 | O(V) | 线性关系 |

## 常见错误与误区

1. **图的表示选择错误**：在稀疏图中使用邻接矩阵，或在稠密图中使用邻接表
2. **有向图和无向图混淆**：在实现中没有正确处理无向图的双向边
3. **环检测错误**：在有向图和无向图中使用相同的环检测方法
4. **路径算法选择错误**：在带负权边的图中使用Dijkstra算法
5. **内存使用不当**：在处理大规模图时没有考虑内存限制

## 架构师视角

作为架构师，你需要：

1. **选择合适的图表示方法**：根据图的密度选择邻接表或邻接矩阵
2. **理解图算法的时间复杂度**：选择适合具体场景的图算法
3. **设计基于图的系统**：如社交网络、推荐系统等
4. **考虑图的规模**：在处理大规模图时需要考虑分布式处理
5. **优化图算法**：根据具体需求优化图算法的性能

## 面试可能的问题

1. 解释图的基本概念和特性
2. 邻接表和邻接矩阵的区别
3. 图的遍历方法有哪些？
4. 如何检测图中的环？
5. 拓扑排序的原理是什么？
6. 图在系统设计中的应用场景

## 延伸学习建议

1. 学习高级图算法，如最小生成树、最大流等
2. 研究图数据库的设计与实现
3. 学习分布式图处理框架，如GraphX
4. 了解图神经网络的应用
5. 实践实现各种图算法

# 示例运行

if __name__ == "__main__":
    # 测试邻接表实现
    print("测试邻接表实现:")
    g = Graph(directed=False)
    g.add_edge('A', 'B')
    g.add_edge('A', 'C')
    g.add_edge('B', 'D')
    g.add_edge('C', 'D')
    g.add_edge('D', 'E')
    print(f"图的表示:\n{g}")
    print(f"顶点: {g.get_vertices()}")
    print(f"边: {g.get_edges()}")
    
    # 测试深度优先搜索
    print("\n深度优先搜索:")
    dfs(g, 'A')
    print()
    
    # 测试广度优先搜索
    print("广度优先搜索:")
    bfs(g, 'A')
    print()
    
    # 测试有向图
    print("\n测试有向图:")
    directed_g = Graph(directed=True)
    directed_g.add_edge('A', 'B')
    directed_g.add_edge('B', 'C')
    directed_g.add_edge('C', 'A')
    directed_g.add_edge('C', 'D')
    print(f"有向图表示:\n{directed_g}")
    
    # 测试环检测
    print(f"有向图是否有环: {has_cycle(directed_g)}")
    
    # 测试拓扑排序
    print("\n测试拓扑排序:")
    topo_g = Graph(directed=True)
    topo_g.add_edge('A', 'B')
    topo_g.add_edge('A', 'C')
    topo_g.add_edge('B', 'D')
    topo_g.add_edge('C', 'D')
    print(f"拓扑排序图:\n{topo_g}")
    print(f"拓扑排序结果: {topological_sort(topo_g)}")
    
    # 测试Dijkstra算法
    print("\n测试Dijkstra算法:")
    weight_g = Graph(directed=True)
    weight_g.add_edge('A', 'B', 1)
    weight_g.add_edge('A', 'C', 4)
    weight_g.add_edge('B', 'C', 2)
    weight_g.add_edge('B', 'D', 5)
    weight_g.add_edge('C', 'D', 1)
    print(f"带权图:\n{weight_g}")
    print(f"最短路径: {dijkstra(weight_g, 'A')}")
    
    # 测试邻接矩阵实现
    print("\n测试邻接矩阵实现:")
    matrix_g = GraphMatrix(['A', 'B', 'C', 'D'], directed=False)
    matrix_g.add_edge('A', 'B', 1)
    matrix_g.add_edge('A', 'C', 2)
    matrix_g.add_edge('B', 'D', 3)
    print(f"邻接矩阵:\n{matrix_g}")
    print(f"顶点: {matrix_g.get_vertices()}")
    print(f"边: {matrix_g.get_edges()}")