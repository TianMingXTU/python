"""
文件名: 05_load_balancing_consistent_hash.py
主题: 一致性哈希负载均衡算法（Consistent Hashing Load Balancing）

学习目标:
1. 理解一致性哈希负载均衡算法的工作原理
2. 掌握一致性哈希负载均衡算法的实现方法
3. 理解一致性哈希负载均衡算法在系统设计中的应用

核心概念详解:
- 一致性哈希：一种特殊的哈希算法，用于解决分布式系统中节点变化时的缓存失效问题
- 哈希环：将哈希空间映射成一个环，节点和数据都映射到环上
- 虚拟节点：为每个物理节点创建多个虚拟节点，以提高哈希分布的均匀性
- 顺时针查找：从数据的哈希值开始，顺时针查找第一个大于等于该哈希值的节点

相关概念:
- 负载均衡：将请求分发到多个服务器，以提高系统的可用性和性能
- 缓存失效：当节点变化时，缓存数据无法找到对应的节点
- 哈希分布：哈希值在哈希空间中的分布情况
- 虚拟节点：为了提高哈希分布的均匀性而创建的虚拟节点

复杂度分析:
- 时间复杂度：O(log n)，其中n是节点数量
- 空间复杂度：O(n)，需要存储节点和虚拟节点的哈希值
- 最坏情况：O(n)，当哈希分布不均匀时

工程意义:
- 在分布式缓存系统中用于数据分片
- 在分布式数据库中用于数据分区
- 在微服务架构中用于服务发现和负载均衡
- 在内容分发网络中用于内容路由

架构关联:
- 它如何影响系统性能：减少节点变化时的缓存失效
- 它如何影响系统扩展性：支持节点的动态添加和移除
- 它如何影响系统稳定性：提高系统的可用性和容错能力

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异：工业级实现可能会使用更高效的哈希函数和数据结构
"""

import hashlib

class ConsistentHashLoadBalancer:
    """
    一致性哈希负载均衡算法实现
    
    特性:
    - 支持添加和移除服务器
    - 支持根据键获取服务器
    - 支持虚拟节点
    """
    
    def __init__(self, virtual_nodes=100):
        """
        初始化一致性哈希负载均衡器
        
        参数:
        - virtual_nodes: 每个物理节点的虚拟节点数量
        """
        self.virtual_nodes = virtual_nodes  # 每个物理节点的虚拟节点数量
        self.hash_ring = {}  # 哈希环，键是哈希值，值是物理节点
        self.sorted_hashes = []  # 排序后的哈希值列表
    
    def _hash(self, key):
        """
        计算键的哈希值
        
        参数:
        - key: 要哈希的键
        
        返回:
        - 哈希值
        """
        hash_obj = hashlib.md5(str(key).encode())
        return int(hash_obj.hexdigest(), 16)
    
    def add_server(self, server):
        """
        添加服务器
        
        参数:
        - server: 服务器信息
        """
        # 为每个物理节点创建多个虚拟节点
        for i in range(self.virtual_nodes):
            # 生成虚拟节点的键
            virtual_key = f"{server}:{i}"
            # 计算虚拟节点的哈希值
            hash_val = self._hash(virtual_key)
            # 将虚拟节点添加到哈希环
            self.hash_ring[hash_val] = server
            # 将哈希值添加到排序列表
            self.sorted_hashes.append(hash_val)
        
        # 对哈希值列表进行排序
        self.sorted_hashes.sort()
    
    def remove_server(self, server):
        """
        移除服务器
        
        参数:
        - server: 服务器信息
        """
        # 移除该服务器对应的所有虚拟节点
        for i in range(self.virtual_nodes):
            virtual_key = f"{server}:{i}"
            hash_val = self._hash(virtual_key)
            if hash_val in self.hash_ring:
                del self.hash_ring[hash_val]
                self.sorted_hashes.remove(hash_val)
    
    def get_server(self, key):
        """
        根据键获取服务器
        
        参数:
        - key: 键
        
        返回:
        - 服务器信息，如果没有服务器则返回None
        """
        if not self.hash_ring:
            return None
        
        # 计算键的哈希值
        hash_val = self._hash(key)
        
        # 查找第一个大于等于该哈希值的节点
        import bisect
        index = bisect.bisect_left(self.sorted_hashes, hash_val)
        
        # 如果索引等于列表长度，说明没有找到大于等于该哈希值的节点，使用第一个节点
        if index == len(self.sorted_hashes):
            index = 0
        
        # 获取对应的哈希值
        selected_hash = self.sorted_hashes[index]
        # 返回对应的服务器
        return self.hash_ring[selected_hash]


# 错误示例
class BuggyConsistentHashLoadBalancer:
    """
    有问题的一致性哈希负载均衡算法实现
    
    问题:
    1. 没有使用虚拟节点，哈希分布不均匀
    2. 没有排序哈希值，查找效率低
    3. 实现逻辑错误
    """
    
    def __init__(self):
        self.hash_ring = {}
    
    def _hash(self, key):
        return hash(key) % 360
    
    def add_server(self, server):
        # 错误：没有使用虚拟节点
        hash_val = self._hash(server)
        self.hash_ring[hash_val] = server
    
    def get_server(self, key):
        # 错误：没有排序哈希值，查找效率低
        hash_val = self._hash(key)
        # 错误：实现逻辑错误
        for h in sorted(self.hash_ring.keys()):
            if h >= hash_val:
                return self.hash_ring[h]
        return list(self.hash_ring.values())[0]


# 示例运行
if __name__ == "__main__":
    print("=== 一致性哈希负载均衡算法示例 ===")
    
    # 创建一致性哈希负载均衡器
    ch_lb = ConsistentHashLoadBalancer(virtual_nodes=10)
    
    # 添加服务器
    servers = ["server1", "server2", "server3", "server4"]
    for server in servers:
        ch_lb.add_server(server)
    
    print("测试一致性哈希负载均衡:")
    print(f"服务器列表: {servers}")
    print(f"每个服务器的虚拟节点数量: 10")
    
    # 测试键的分配
    print("\n键的分配结果:")
    keys = ["key1", "key2", "key3", "key4", "key5", "key6", "key7", "key8", "key9", "key10"]
    server_counts = {server: 0 for server in servers}
    
    for key in keys:
        server = ch_lb.get_server(key)
        server_counts[server] += 1
        print(f"键 '{key}' 分配到服务器: {server}")
    
    print("\n服务器分配统计:")
    for server, count in server_counts.items():
        print(f"{server}: {count} 个键")
    
    # 测试移除服务器
    print("\n移除服务器 'server2':")
    ch_lb.remove_server("server2")
    
    # 测试移除后的键分配
    print("\n移除后的键分配结果:")
    server_counts = {server: 0 for server in servers if server != "server2"}
    
    for key in keys:
        server = ch_lb.get_server(key)
        server_counts[server] += 1
        print(f"键 '{key}' 分配到服务器: {server}")
    
    print("\n服务器分配统计:")
    for server, count in server_counts.items():
        print(f"{server}: {count} 个键")


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    
    # 测试不同服务器数量的性能
    server_counts = [10, 100, 1000]
    
    for count in server_counts:
        print(f"\n测试 {count} 个服务器的性能:")
        
        # 创建一致性哈希负载均衡器
        ch_lb = ConsistentHashLoadBalancer(virtual_nodes=10)
        for i in range(count):
            ch_lb.add_server(f"server{i}")
        
        # 测试添加服务器的性能
        start_time = time.time()
        ch_lb.add_server(f"server{count}")
        add_time = time.time() - start_time
        print(f"添加服务器耗时: {add_time:.4f} 秒")
        
        # 测试移除服务器的性能
        start_time = time.time()
        ch_lb.remove_server(f"server{count}")
        remove_time = time.time() - start_time
        print(f"移除服务器耗时: {remove_time:.4f} 秒")
        
        # 测试获取服务器的性能
        start_time = time.time()
        for i in range(100000):
            ch_lb.get_server(f"key{i}")
        get_time = time.time() - start_time
        print(f"获取服务器 100000 次耗时: {get_time:.4f} 秒")


# 架构视角总结
"""
一致性哈希负载均衡算法在系统架构中的应用：

1. 分布式缓存系统：
   - 用于数据分片，将缓存数据均匀分布到多个缓存节点
   - 减少节点变化时的缓存失效
   - 提高缓存系统的可用性和扩展性

2. 分布式数据库：
   - 用于数据分区，将数据均匀分布到多个数据库节点
   - 支持数据库节点的动态扩缩容
   - 提高数据库系统的处理能力

3. 微服务架构：
   - 用于服务发现和负载均衡
   - 支持服务实例的动态注册和注销
   - 提高服务的可用性和可靠性

4. 内容分发网络：
   - 用于内容路由，将用户请求路由到最近的内容节点
   - 提高内容分发的效率和速度
   - 减少网络延迟

5. 分布式存储系统：
   - 用于数据分布，将数据均匀分布到多个存储节点
   - 支持存储节点的动态扩缩容
   - 提高存储系统的容量和性能

设计考虑因素：
- 虚拟节点数量：虚拟节点数量越多，哈希分布越均匀，但内存使用也越多
- 哈希函数选择：选择具有良好分布性的哈希函数
- 节点健康检查：定期检查节点是否可用
- 故障转移：当节点失效时，如何将流量转移到其他节点
- 监控和告警：监控哈希分布和节点状态
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是一致性哈希？它的工作原理是什么？
2. 一致性哈希如何解决缓存失效问题？
3. 什么是虚拟节点？它的作用是什么？
4. 如何实现一致性哈希？
5. 一致性哈希的时间复杂度和空间复杂度是多少？
6. 如何选择合适的虚拟节点数量？
7. 一致性哈希在系统设计中的应用场景有哪些？
8. 如何处理节点故障？
9. 一致性哈希的优缺点是什么？
10. 如何优化一致性哈希的性能？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习一致性哈希的变种，如 rendezvous hashing
2. 研究如何在分布式系统中实现一致性哈希
3. 了解一致性哈希在Redis Cluster中的应用
4. 学习如何使用一致性哈希实现分布式锁
5. 研究一致性哈希在Kubernetes中的应用
6. 学习如何监控和优化一致性哈希的性能
7. 了解一致性哈希在区块链中的应用
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
