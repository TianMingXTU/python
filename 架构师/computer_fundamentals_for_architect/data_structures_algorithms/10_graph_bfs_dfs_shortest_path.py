"""
文件名: 10_graph_bfs_dfs_shortest_path.py
主题: 图 + BFS/DFS + 最短路径入门（Dijkstra 的最小堆实现）

本文件把图的三类基础问题写成可运行代码：
- BFS：无权图“最少边数”的最短路
- DFS：可达性/连通性
- Dijkstra：非负权图的最短路（用最小堆优化）

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass


Graph = dict[str, list[str]]
WeightedGraph = dict[str, list[tuple[str, int]]]


def bfs_shortest_path_unweighted(g: Graph, start: str, goal: str) -> list[str]:
    # 无权图最短路（按边数最少）：BFS
    q: deque[str] = deque([start])
    prev: dict[str, str | None] = {start: None}
    # 概念：BFS Frontier（搜索前沿）与 prev 反向指针
    # 定义：BFS 用队列维护“当前层的前沿”；prev 记录每个节点第一次被发现时的前驱，用于回溯路径。
    # 作用：队列保证按层扩展，因此第一次到达 goal 时就是最少边数路径；prev 让我们在 O(path_len) 重建路径。
    # 关联：在系统里可用于“最少跳数”路由、依赖层级、传播层级；prev 结构等价于一棵 BFS 树。
    # 数据流：start 入队并 prev[start]=None -> popleft 得到 cur -> 扩展邻居 nxt -> 首次发现则 prev[nxt]=cur 并入队 -> 直到发现 goal 或队列空。

    while q:
        cur = q.popleft()
        if cur == goal:
            break
        for nxt in g.get(cur, []):
            if nxt in prev:
                continue
            prev[nxt] = cur
            q.append(nxt)

    if goal not in prev:
        return []
    path: list[str] = []
    cur2: str | None = goal
    while cur2 is not None:
        path.append(cur2)
        cur2 = prev[cur2]
    path.reverse()
    return path


def dfs_reachable(g: Graph, start: str) -> set[str]:
    # DFS 可用于“可达性/连通性”问题
    stack = [start]
    seen: set[str] = set()
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        for nxt in g.get(cur, []):
            if nxt not in seen:
                stack.append(nxt)
    return seen
    # 概念：DFS Stack（深度优先栈）与可达性闭包
    # 定义：DFS 用栈（或递归调用栈）把搜索沿一条路径深入；seen 记录已访问节点，避免重复访问与无限环。
    # 作用：这里返回从 start 出发可达的节点集合，相当于求 reachable set。
    # 关联：服务依赖、权限继承、引用关系都常需要可达性分析；工程上必须考虑图中存在环，seen 是必备防护。
    # 数据流：stack=[start] -> pop cur -> 若未见则加入 seen -> 把邻居入栈 -> 直到栈空 -> 输出 seen。


@dataclass(frozen=True)
class DijkstraResult:
    dist: dict[str, int]
    prev: dict[str, str | None]


def dijkstra(g: WeightedGraph, start: str) -> DijkstraResult:
    # 教学版 Dijkstra：所有边权必须非负
    dist: dict[str, int] = {start: 0}
    prev: dict[str, str | None] = {start: None}
    pq: list[tuple[int, str]] = [(0, start)]

    while pq:
        d, u = heapq.heappop(pq)
        if d != dist.get(u, 10**18):
            continue  # 过期条目
        for v, w in g.get(u, []):
            nd = d + w
            if nd < dist.get(v, 10**18):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
        # 概念：Min-Heap Priority Queue（最小堆优先队列）与过期条目
        # 定义：Dijkstra 每次从未确定节点中选择当前 dist 最小者；用最小堆实现可把选择代价降到 O(log V)。
        # 作用：pq 存 (distance,node)；当一个节点被“更短路径”更新时，旧条目仍可能留在堆里，因此用 d!=dist[u] 跳过过期条目。
        # 关联：这种“允许重复入堆 + 跳过过期”的写法在工程里很常见（简化实现）；权重必须非负，否则贪心选择不成立。
        # 数据流：初始化 dist[start]=0 入堆 -> 循环 pop 最小 (d,u) -> 若过期则丢弃 -> 遍历边(u->v,w) 计算 nd -> 若更小则更新 dist/prev 并把 (nd,v) 入堆。

    return DijkstraResult(dist=dist, prev=prev)


def reconstruct(prev: dict[str, str | None], goal: str) -> list[str]:
    if goal not in prev:
        return []
    path: list[str] = []
    cur: str | None = goal
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path


def demo_bfs_dfs() -> None:
    print("\n=== BFS/DFS 可运行示例 ===")
    g: Graph = {
        "A": ["B", "C"],
        "B": ["D", "E"],
        "C": ["F"],
        "D": [],
        "E": ["F"],
        "F": [],
    }
    print("DFS reachable from A ->", dfs_reachable(g, "A"))
    print("BFS shortest path A -> F ->", bfs_shortest_path_unweighted(g, "A", "F"))

    print("架构联想：无权图最短路常用于“最少跳数”（例如服务调用层数、网络跳数）问题。")


def demo_dijkstra() -> None:
    print("\n=== Dijkstra 最短路径（非负权） ===")
    wg: WeightedGraph = {
        "S": [("A", 4), ("B", 2)],
        "A": [("C", 3)],
        "B": [("A", 1), ("D", 4)],
        "C": [("D", 1)],
        "D": [],
    }
    res = dijkstra(wg, "S")
    for node in ["A", "B", "C", "D"]:
        print(f"dist(S->{node}) = {res.dist.get(node)}, path = {reconstruct(res.prev, node)}")

    print("架构联想：权重可以是延迟、成本、风险；真实系统里常做近似与缓存。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 把 BFS/DFS 混用：BFS 适合无权最短路；DFS 不保证最短。")
    print("2) 用 Dijkstra 处理负权：负权需要 Bellman-Ford 等算法。")
    print("3) 忽略图规模：O(E log V) 在大图上也可能很慢，需要剪枝、分层、近似、离线计算。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 图是分布式系统的“结构底座”：依赖、拓扑、传播、调度都可以用图表达。")
    print("- 选择 BFS/DFS/最短路算法时，要先明确目标：可达性？最少跳数？最小成本？")
    print("- 面试常问：BFS/DFS 的差异？Dijkstra 为什么用堆？复杂度是多少？")


def main() -> None:
    demo_bfs_dfs()
    demo_dijkstra()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
