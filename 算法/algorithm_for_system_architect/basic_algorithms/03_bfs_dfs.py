"""
文件名: 03_bfs_dfs.py
主题: 广度优先搜索(BFS)和深度优先搜索(DFS)算法

学习目标:
1. 理解BFS和DFS的基本概念和工作原理
2. 掌握它们的实现方法和时间空间复杂度
3. 理解它们在系统设计中的应用场景

核心概念详解:
- BFS (Breadth-First Search): 广度优先搜索，从根节点开始，先访问所有相邻节点，然后再访问这些节点的相邻节点，逐层扩展
- DFS (Depth-First Search): 深度优先搜索，从根节点开始，沿着一条路径尽可能深入，直到不能继续为止，然后回溯
- 图的遍历: 访问图中所有节点的过程，BFS和DFS是两种主要的遍历方法

相关概念:
- 队列: BFS的核心数据结构，用于存储待访问的节点
- 栈: DFS的核心数据结构，用于存储待访问的节点或回溯信息
- 访问标记: 用于避免重复访问节点，防止无限循环
- 树的遍历: 前序、中序、后序遍历都属于DFS的变体

复杂度分析:
- 时间复杂度: O(V + E)，其中V是节点数，E是边数
- 空间复杂度: O(V)，需要存储访问标记和队列/栈
- 最坏情况: 图是完全连通的，需要存储所有节点

工程意义:
- 在网络爬虫中用于遍历网页链接
- 在社交网络中用于查找最短路径或六度分隔理论
- 在游戏开发中用于寻路算法
- 在依赖分析中用于拓扑排序
- 在垃圾回收中用于标记-清除算法

架构关联:
- 影响系统的搜索效率和内存使用
- 在分布式系统中，BFS可用于网络拓扑发现
- 在实时系统中，DFS可能导致栈溢出，需要谨慎使用

注意:
- 这是教学实现，工业级实现可能会有更多优化
- 对于大型图，需要考虑内存使用和性能优化
"""

from collections import deque


class Graph:
    """图的邻接表实现"""
    def __init__(self, num_vertices):
        self.num_vertices = num_vertices
        self.adj_list = [[] for _ in range(num_vertices)]
    
    def add_edge(self, src, dest):
        """添加边"""
        self.adj_list[src].append(dest)
        # 如果是无向图，还需要添加反向边
        # self.adj_list[dest].append(src)
    
    def bfs(self, start_vertex):
        """
        广度优先搜索实现
        使用队列存储待访问的节点
        """
        # 标记所有节点为未访问
        visited = [False] * self.num_vertices
        # 创建一个队列
        queue = deque()
        
        # 标记起始节点为已访问并加入队列
        visited[start_vertex] = True
        queue.append(start_vertex)
        
        result = []
        
        while queue:
            # 出队一个节点并访问
            current_vertex = queue.popleft()
            result.append(current_vertex)
            
            # 遍历所有相邻节点
            for neighbor in self.adj_list[current_vertex]:
                if not visited[neighbor]:
                    visited[neighbor] = True
                    queue.append(neighbor)
        
        return result
    
    def dfs_recursive(self, start_vertex):
        """
        递归实现的深度优先搜索
        """
        visited = [False] * self.num_vertices
        result = []
        
        def dfs_util(vertex):
            visited[vertex] = True
            result.append(vertex)
            
            for neighbor in self.adj_list[vertex]:
                if not visited[neighbor]:
                    dfs_util(neighbor)
        
        dfs_util(start_vertex)
        return result
    
    def dfs_iterative(self, start_vertex):
        """
        迭代实现的深度优先搜索
        使用栈代替递归调用栈
        """
        visited = [False] * self.num_vertices
        stack = []
        result = []
        
        # 压入起始节点
        stack.append(start_vertex)
        
        while stack:
            # 弹出一个节点
            current_vertex = stack.pop()
            
            if not visited[current_vertex]:
                visited[current_vertex] = True
                result.append(current_vertex)
                
                # 压入所有未访问的邻居（注意顺序，为了保持与递归版本一致，逆序压入）
                for neighbor in reversed(self.adj_list[current_vertex]):
                    if not visited[neighbor]:
                        stack.append(neighbor)
        
        return result


def tree_bfs(root):
    """
    树的广度优先遍历
    适用于层序遍历
    """
    if not root:
        return []
    
    result = []
    queue = deque([root])
    
    while queue:
        level_size = len(queue)
        level = []
        
        for _ in range(level_size):
            node = queue.popleft()
            level.append(node.val)
            
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        
        result.append(level)
    
    return result

def tree_dfs_preorder(root):
    """
    树的前序遍历 (DFS)
    根 -> 左 -> 右
    """
    result = []
    
    def preorder(node):
        if not node:
            return
        result.append(node.val)
        preorder(node.left)
        preorder(node.right)
    
    preorder(root)
    return result

def tree_dfs_inorder(root):
    """
    树的中序遍历 (DFS)
    左 -> 根 -> 右
    """
    result = []
    
    def inorder(node):
        if not node:
            return
        inorder(node.left)
        result.append(node.val)
        inorder(node.right)
    
    inorder(root)
    return result

def tree_dfs_postorder(root):
    """
    树的后序遍历 (DFS)
    左 -> 右 -> 根
    """
    result = []
    
    def postorder(node):
        if not node:
            return
        postorder(node.left)
        postorder(node.right)
        result.append(node.val)
    
    postorder(root)
    return result


# 示例树节点类
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# 错误示例与常见误区
def bfs_without_visited_check():
    """
    错误示例：BFS没有访问标记检查
    会导致无限循环
    """
    def faulty_bfs(graph, start):
        queue = deque([start])
        result = []
        
        while queue:
            current = queue.popleft()
            result.append(current)
            # 没有检查是否已访问，可能导致无限循环
            for neighbor in graph.adj_list[current]:
                queue.append(neighbor)
        
        return result
    
    # 创建一个有环的图
    g = Graph(3)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    g.add_edge(2, 0)  # 形成环
    
    # 这会导致无限循环，因为节点会被重复加入队列
    # print(faulty_bfs(g, 0))


def dfs_recursive_stack_overflow():
    """
    错误示例：递归DFS可能导致栈溢出
    对于深度很大的图，递归调用会超出Python的递归深度限制
    """
    # 创建一个深度很大的链状图
    g = Graph(10000)
    for i in range(9999):
        g.add_edge(i, i+1)
    
    # 这可能会导致栈溢出
    # print(g.dfs_recursive(0))


def main():
    """示例运行"""
    # 创建一个图
    g = Graph(6)
    g.add_edge(0, 1)
    g.add_edge(0, 2)
    g.add_edge(1, 3)
    g.add_edge(1, 4)
    g.add_edge(2, 4)
    g.add_edge(3, 5)
    g.add_edge(4, 5)
    
    print("图的邻接表:")
    for i, adj in enumerate(g.adj_list):
        print(f"{i}: {adj}")
    
    print("\nBFS遍历结果:", g.bfs(0))
    print("递归DFS遍历结果:", g.dfs_recursive(0))
    print("迭代DFS遍历结果:", g.dfs_iterative(0))
    
    # 创建一个二叉树
    #       1
    #      / \
    #     2   3
    #    / \ / \
    #   4  5 6  7
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.right = TreeNode(3)
    root.left.left = TreeNode(4)
    root.left.right = TreeNode(5)
    root.right.left = TreeNode(6)
    root.right.right = TreeNode(7)
    
    print("\n树的BFS遍历（层序）:", tree_bfs(root))
    print("树的前序遍历:", tree_dfs_preorder(root))
    print("树的中序遍历:", tree_dfs_inorder(root))
    print("树的后序遍历:", tree_dfs_postorder(root))


if __name__ == "__main__":
    main()


"""
性能分析:
- BFS:
  - 时间复杂度: O(V + E)，每个节点和边都被访问一次
  - 空间复杂度: O(V)，最坏情况下队列需要存储所有节点
  - 优点: 找到最短路径（无权图）
  - 缺点: 内存消耗较大，对于大型图可能不适用

- DFS:
  - 时间复杂度: O(V + E)，每个节点和边都被访问一次
  - 空间复杂度: O(V)（递归版本）或 O(V)（迭代版本）
  - 优点: 内存消耗相对较小，适合深度优先搜索
  - 缺点: 递归版本可能导致栈溢出，不保证找到最短路径

工程应用场景:
1. BFS应用:
   - 最短路径查找（无权图）
   - 网络爬虫的广度优先抓取
   - 社交网络中的好友推荐
   - 游戏中的寻路算法
   - 垃圾回收中的标记-清除算法

2. DFS应用:
   - 拓扑排序
   - 连通性检测
   - 图的环检测
   - 树的遍历
   - 迷宫求解
   - 回溯算法（如八皇后问题）

架构视角总结:
- 在系统设计中，选择BFS还是DFS取决于具体场景：
  - 需要最短路径时选择BFS
  - 内存有限时选择DFS
  - 递归深度较大时使用迭代版DFS

- 在分布式系统中：
  - BFS可用于网络拓扑发现
  - DFS可用于分布式任务调度

- 在实时系统中：
  - 需要避免递归DFS，防止栈溢出
  - 对于大型图，可能需要考虑使用迭代版本或内存优化

面试问法:
1. 解释BFS和DFS的区别，以及它们的时间空间复杂度
2. 如何用BFS找到无权图中的最短路径
3. 递归DFS和迭代DFS的区别，什么时候使用迭代版本
4. 如何在BFS和DFS中处理环
5. 树的前序、中序、后序遍历与DFS的关系
6. BFS和DFS在实际系统中的应用场景

延伸学习建议:
1. 学习图的高级算法：Dijkstra算法、Bellman-Ford算法、Floyd-Warshall算法
2. 学习拓扑排序的实现和应用
3. 学习如何在大规模图中优化BFS和DFS的性能
4. 了解图数据库（如Neo4j）中的遍历实现
5. 学习如何在分布式系统中实现BFS和DFS
6. 实践项目：实现一个简单的网络爬虫，使用BFS遍历网页链接
"""
