"""
文件名: 03_consistent_hash_router.py
主题: 一致性哈希路由系统

学习目标:
1. 理解一致性哈希算法的工作原理
2. 理解虚拟节点的作用和实现
3. 理解一致性哈希在负载均衡中的应用

核心概念详解:
- 一致性哈希: 一种哈希算法，用于将键值均匀分布到多个节点上，同时在节点添加或删除时最小化键值的重新分布
- 虚拟节点: 为每个物理节点创建多个虚拟节点，以增加哈希环上的节点密度，提高负载均衡效果
- 哈希环: 一个环形结构，用于表示所有可能的哈希值范围
- 节点映射: 将物理节点映射到哈希环上的过程

相关概念:
- 负载均衡: 将请求均匀分布到多个服务器上的技术
- 分布式缓存: 使用多个节点存储缓存数据的系统
- 分片: 将数据分成多个部分存储在不同节点上的过程
- 节点迁移: 当节点添加或删除时，数据从一个节点移动到另一个节点的过程

复杂度分析:
- 时间复杂度: 
  - 节点添加: O(k log n)，其中 k 是虚拟节点数量，n 是总节点数量
  - 节点删除: O(k log n)
  - 路由查询: O(log n)
- 空间复杂度: O(nk)，其中 n 是物理节点数量，k 是每个物理节点的虚拟节点数量
- 最坏情况: O(n)（当哈希环上的节点分布极不均匀时）
- 平均情况: O(log n)

工程意义:
- 在分布式缓存系统中用于数据分片
- 在负载均衡器中用于请求分发
- 在分布式数据库中用于数据分区
- 在微服务架构中用于服务发现和路由

架构关联:
- 它如何影响系统性能: 减少了节点添加或删除时的数据迁移量，提高了系统的稳定性
- 它如何影响扩展性: 支持动态添加或删除节点，无需重启整个系统
- 它如何影响稳定性: 当节点故障时，只有少量数据需要重新路由，减少了系统的波动

注意:
- 这是教学实现，接近工业级实现的核心逻辑
- 与真实工业实现的差异: 工业级实现会考虑更多的优化，如一致性哈希的变体（如 rendezvous hashing）和更高效的路由算法
"""

import hashlib
import bisect
import random

class ConsistentHashRouter:
    """一致性哈希路由系统"""
    def __init__(self, virtual_nodes=100):
        """
        初始化一致性哈希路由系统
        
        Args:
            virtual_nodes: 每个物理节点的虚拟节点数量
        """
        self.virtual_nodes = virtual_nodes
        self.hash_ring = []  # 存储哈希值
        self.node_map = {}  # 哈希值到物理节点的映射
        self.nodes = set()  # 存储所有物理节点
    
    def _hash(self, key):
        """
        计算键的哈希值
        
        Args:
            key: 要哈希的键
        
        Returns:
            int: 哈希值
        """
        return int(hashlib.md5(str(key).encode()).hexdigest(), 16)
    
    def add_node(self, node):
        """
        添加节点到哈希环
        
        Args:
            node: 节点标识符
        """
        if node in self.nodes:
            return
        
        self.nodes.add(node)
        
        # 添加虚拟节点
        for i in range(self.virtual_nodes):
            virtual_key = f"{node}:{i}"
            hash_value = self._hash(virtual_key)
            bisect.insort(self.hash_ring, hash_value)
            self.node_map[hash_value] = node
    
    def remove_node(self, node):
        """
        从哈希环中删除节点
        
        Args:
            node: 节点标识符
        """
        if node not in self.nodes:
            return
        
        self.nodes.remove(node)
        
        # 删除虚拟节点
        to_remove = []
        for hash_value, n in self.node_map.items():
            if n == node:
                to_remove.append(hash_value)
        
        for hash_value in to_remove:
            del self.node_map[hash_value]
            index = bisect.bisect_left(self.hash_ring, hash_value)
            if index < len(self.hash_ring) and self.hash_ring[index] == hash_value:
                self.hash_ring.pop(index)
    
    def get_node(self, key):
        """
        获取键对应的节点
        
        Args:
            key: 要查找的键
        
        Returns:
            str: 对应的节点标识符
        """
        if not self.hash_ring:
            return None
        
        hash_value = self._hash(key)
        index = bisect.bisect_left(self.hash_ring, hash_value)
        
        # 如果索引超出范围，使用第一个节点
        if index == len(self.hash_ring):
            index = 0
        
        return self.node_map[self.hash_ring[index]]
    
    def get_all_nodes(self):
        """
        获取所有物理节点
        
        Returns:
            set: 所有物理节点的集合
        """
        return self.nodes.copy()
    
    def get_load_distribution(self):
        """
        获取节点负载分布
        
        Returns:
            dict: 节点到负载的映射
        """
        load = {node: 0 for node in self.nodes}
        
        # 模拟10000个键的分布
        for i in range(10000):
            key = f"key_{i}"
            node = self.get_node(key)
            if node:
                load[node] += 1
        
        return load

# 错误示例：没有使用虚拟节点的一致性哈希
class BadConsistentHashRouter:
    """没有使用虚拟节点的一致性哈希（错误示例）"""
    def __init__(self):
        self.hash_ring = []
        self.node_map = {}
        self.nodes = set()
    
    def _hash(self, key):
        return int(hashlib.md5(str(key).encode()).hexdigest(), 16)
    
    def add_node(self, node):
        if node in self.nodes:
            return
        
        self.nodes.add(node)
        hash_value = self._hash(node)
        bisect.insort(self.hash_ring, hash_value)
        self.node_map[hash_value] = node
    
    def get_node(self, key):
        if not self.hash_ring:
            return None
        
        hash_value = self._hash(key)
        index = bisect.bisect_left(self.hash_ring, hash_value)
        if index == len(self.hash_ring):
            index = 0
        
        return self.node_map[self.hash_ring[index]]

# 示例：模拟分布式缓存系统
class DistributedCache:
    """分布式缓存系统"""
    def __init__(self, nodes, virtual_nodes=100):
        """
        初始化分布式缓存系统
        
        Args:
            nodes: 节点列表
            virtual_nodes: 每个物理节点的虚拟节点数量
        """
        self.router = ConsistentHashRouter(virtual_nodes)
        self.cache = {node: {} for node in nodes}
        
        # 添加所有节点
        for node in nodes:
            self.router.add_node(node)
    
    def set(self, key, value):
        """
        设置缓存
        
        Args:
            key: 缓存键
            value: 缓存值
        """
        node = self.router.get_node(key)
        if node:
            self.cache[node][key] = value
            return True
        return False
    
    def get(self, key):
        """
        获取缓存
        
        Args:
            key: 缓存键
        
        Returns:
            object: 缓存值，如果不存在则返回None
        """
        node = self.router.get_node(key)
        if node and key in self.cache[node]:
            return self.cache[node][key]
        return None
    
    def add_node(self, node):
        """
        添加节点
        
        Args:
            node: 节点标识符
        """
        self.router.add_node(node)
        self.cache[node] = {}
        
        # 重新分布数据
        self._rebalance()
    
    def remove_node(self, node):
        """
        删除节点
        
        Args:
            node: 节点标识符
        """
        if node not in self.cache:
            return
        
        # 保存要迁移的数据
        data_to_migrate = self.cache[node]
        
        # 从路由中删除节点
        self.router.remove_node(node)
        del self.cache[node]
        
        # 迁移数据
        for key, value in data_to_migrate.items():
            self.set(key, value)
    
    def _rebalance(self):
        """
        重新平衡数据分布
        """
        all_data = {}
        
        # 收集所有数据
        for node, data in self.cache.items():
            all_data.update(data)
            data.clear()
        
        # 重新分布数据
        for key, value in all_data.items():
            self.set(key, value)
    
    def get_stats(self):
        """
        获取缓存统计信息
        
        Returns:
            dict: 统计信息
        """
        stats = {}
        for node, data in self.cache.items():
            stats[node] = len(data)
        return stats

# 性能测试函数
def performance_test():
    """性能测试"""
    print("=== 性能测试 ===")
    
    # 测试一致性哈希路由
    router = ConsistentHashRouter(virtual_nodes=100)
    nodes = [f"node_{i}" for i in range(10)]
    
    # 添加节点
    for node in nodes:
        router.add_node(node)
    
    # 测试路由性能
    start_time = random.random()
    for i in range(100000):
        key = f"key_{i}"
        router.get_node(key)
    end_time = random.random()
    print(f"路由100000个键耗时: {(end_time - start_time) * 1000:.2f} 毫秒")
    
    # 测试负载分布
    load = router.get_load_distribution()
    print("\n节点负载分布:")
    for node, count in load.items():
        print(f"{node}: {count} 个键")
    
    # 计算负载标准差
    values = list(load.values())
    mean = sum(values) / len(values)
    variance = sum((v - mean) ** 2 for v in values) / len(values)
    std_dev = variance ** 0.5
    print(f"\n负载标准差: {std_dev:.2f}")
    print("=== 性能测试完成 ===")

# 主函数
if __name__ == "__main__":
    print("=== 一致性哈希路由系统示例 ===")
    
    # 创建一致性哈希路由器
    router = ConsistentHashRouter(virtual_nodes=100)
    
    # 添加节点
    nodes = ["node1", "node2", "node3", "node4", "node5"]
    for node in nodes:
        router.add_node(node)
    
    print(f"添加的节点: {router.get_all_nodes()}")
    
    # 测试路由
    test_keys = ["user1", "user2", "user3", "user4", "user5", "product1", "product2", "product3"]
    print("\n路由测试:")
    for key in test_keys:
        node = router.get_node(key)
        print(f"键 '{key}' 路由到节点: {node}")
    
    # 测试负载分布
    print("\n负载分布测试:")
    load = router.get_load_distribution()
    for node, count in load.items():
        print(f"节点 {node}: {count} 个键")
    
    # 测试添加节点
    print("\n添加节点 node6:")
    router.add_node("node6")
    print(f"当前节点: {router.get_all_nodes()}")
    
    # 测试添加节点后的路由
    print("\n添加节点后的路由测试:")
    for key in test_keys:
        node = router.get_node(key)
        print(f"键 '{key}' 路由到节点: {node}")
    
    # 测试删除节点
    print("\n删除节点 node3:")
    router.remove_node("node3")
    print(f"当前节点: {router.get_all_nodes()}")
    
    # 测试删除节点后的路由
    print("\n删除节点后的路由测试:")
    for key in test_keys:
        node = router.get_node(key)
        print(f"键 '{key}' 路由到节点: {node}")
    
    # 测试分布式缓存
    print("\n=== 分布式缓存测试 ===")
    cache = DistributedCache(["cache1", "cache2", "cache3"])
    
    # 设置缓存
    cache.set("user:1", {"name": "Alice", "age": 30})
    cache.set("user:2", {"name": "Bob", "age": 25})
    cache.set("product:1", {"name": "iPhone", "price": 999})
    
    # 获取缓存
    print("获取缓存:")
    print(f"user:1: {cache.get('user:1')}")
    print(f"user:2: {cache.get('user:2')}")
    print(f"product:1: {cache.get('product:1')}")
    
    # 查看缓存统计
    print("\n缓存统计:")
    stats = cache.get_stats()
    for node, count in stats.items():
        print(f"节点 {node}: {count} 个缓存项")
    
    # 添加节点
    print("\n添加节点 cache4:")
    cache.add_node("cache4")
    
    # 查看添加节点后的缓存统计
    print("添加节点后的缓存统计:")
    stats = cache.get_stats()
    for node, count in stats.items():
        print(f"节点 {node}: {count} 个缓存项")
    
    # 运行性能测试
    performance_test()

# 架构视角总结:
"""
一致性哈希路由系统是分布式系统中的重要组件，它具有以下优势：

1. 负载均衡: 通过虚拟节点机制，将键值均匀分布到各个节点上
2. 最小化数据迁移: 当节点添加或删除时，只有少量数据需要重新路由
3. 可扩展性: 支持动态添加或删除节点，无需重启整个系统
4. 容错性: 当节点故障时，只有该节点负责的部分数据需要重新路由

在实际系统中，一致性哈希的应用场景包括：
- 分布式缓存系统（如Redis Cluster）
- 负载均衡器（如Nginx的一致性哈希模块）
- 分布式数据库的分片策略
- 微服务架构的服务发现和路由

架构师需要理解一致性哈希的工作原理，以便在设计分布式系统时选择合适的分片策略，平衡系统的性能、可扩展性和可靠性。
"""

# 面试问法:
"""
1. 什么是一致性哈希？它解决了什么问题？
2. 虚拟节点的作用是什么？如何确定虚拟节点的数量？
3. 一致性哈希在分布式缓存系统中的应用是什么？
4. 如何处理一致性哈希中的节点故障？
5. 一致性哈希与其他哈希分片方法相比有什么优势？
6. 如何优化一致性哈希的性能？
"""

# 延伸学习建议:
"""
1. 学习一致性哈希的变体，如 rendezvous hashing 和 jump consistent hashing
2. 研究 Redis Cluster 的分片策略实现
3. 了解负载均衡器中的一致性哈希应用
4. 实现一个支持自动节点发现和故障转移的一致性哈希系统
5. 学习分布式系统中的数据一致性和复制策略
"""
