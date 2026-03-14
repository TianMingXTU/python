"""
文件名: 05_consistent_hashing.py
主题: Consistent Hashing（一致性哈希）

学习目标:
1. 理解一致性哈希的基本原理和实现
2. 掌握一致性哈希的核心操作和时间复杂度
3. 理解一致性哈希在系统设计中的应用

核心概念详解:
- 一致性哈希: 一种哈希算法，用于将键均匀分布到多个节点上，同时最小化节点增减时的键重分配
- 哈希环: 将哈希空间映射成一个环，节点和键都映射到环上
- 虚拟节点: 为每个物理节点创建多个虚拟节点，以增加哈希分布的均匀性
- 顺时针查找: 对于一个键，在哈希环上顺时针找到第一个大于等于它的节点

相关概念:
- 哈希函数: 将键映射到哈希空间
- 负载均衡: 一致性哈希是一种负载均衡策略
- 分布式系统: 一致性哈希常用于分布式系统中的数据分片
- 缓存集群: 一致性哈希常用于缓存集群的节点管理

复杂度分析:
- 时间复杂度: 查找操作的时间复杂度为 O(log n)，其中 n 是节点数量
- 空间复杂度: O(n)，其中 n 是节点数量（包括虚拟节点）
- 节点增减时的影响: 只影响哈希环上相邻的节点

工程意义:
- 在分布式缓存中应用：如Redis集群、Memcached集群
- 在数据库分片时应用：如Cassandra、MongoDB等
- 在负载均衡中应用：如Nginx的一致性哈希负载均衡
- 在分布式存储中应用：如Ceph、GlusterFS等

架构关联:
- 影响系统的可扩展性和可用性
- 在分布式系统中，一致性哈希可以减少节点增减时的数据迁移
- 在高可用系统中，一致性哈希可以实现自动故障转移

注意:
- 这是教学实现，工业级实现可能会有更多优化
- 虚拟节点的数量需要根据实际情况调整，以达到更好的负载均衡效果
"""

import hashlib
import bisect


class ConsistentHashing:
    """
    一致性哈希的实现
    """
    def __init__(self, nodes=None, virtual_nodes=100):
        """
        初始化一致性哈希
        :param nodes: 初始节点列表
        :param virtual_nodes: 每个物理节点的虚拟节点数量
        """
        self.virtual_nodes = virtual_nodes  # 每个物理节点的虚拟节点数量
        self.ring = []  # 哈希环，存储虚拟节点的哈希值
        self.node_map = {}  # 虚拟节点哈希值到物理节点的映射
        
        # 添加初始节点
        if nodes:
            for node in nodes:
                self.add_node(node)
    
    def _hash(self, key):
        """
        计算键的哈希值
        :param key: 要哈希的键
        :return: 哈希值
        """
        # 使用MD5哈希函数
        hash_obj = hashlib.md5(key.encode())
        return int(hash_obj.hexdigest(), 16)
    
    def add_node(self, node):
        """
        添加节点
        :param node: 要添加的节点
        """
        # 为每个物理节点创建多个虚拟节点
        for i in range(self.virtual_nodes):
            # 生成虚拟节点的键
            virtual_node_key = f"{node}:{i}"
            # 计算虚拟节点的哈希值
            hash_value = self._hash(virtual_node_key)
            # 将虚拟节点的哈希值添加到哈希环
            bisect.insort(self.ring, hash_value)
            # 记录虚拟节点哈希值到物理节点的映射
            self.node_map[hash_value] = node
    
    def remove_node(self, node):
        """
        移除节点
        :param node: 要移除的节点
        """
        # 移除该节点对应的所有虚拟节点
        for i in range(self.virtual_nodes):
            # 生成虚拟节点的键
            virtual_node_key = f"{node}:{i}"
            # 计算虚拟节点的哈希值
            hash_value = self._hash(virtual_node_key)
            # 从哈希环中移除虚拟节点的哈希值
            if hash_value in self.ring:
                self.ring.remove(hash_value)
                del self.node_map[hash_value]
    
    def get_node(self, key):
        """
        获取键对应的节点
        :param key: 键
        :return: 对应的节点
        """
        if not self.ring:
            return None
        
        # 计算键的哈希值
        hash_value = self._hash(key)
        
        # 在哈希环上顺时针找到第一个大于等于键哈希值的虚拟节点
        index = bisect.bisect_left(self.ring, hash_value)
        
        # 如果索引等于哈希环的长度，说明需要回到哈希环的开始
        if index == len(self.ring):
            index = 0
        
        # 获取对应的虚拟节点哈希值
        virtual_node_hash = self.ring[index]
        # 返回对应的物理节点
        return self.node_map[virtual_node_hash]
    
    def get_all_nodes(self):
        """
        获取所有物理节点
        :return: 物理节点集合
        """
        return list(set(self.node_map.values()))


# 错误示例与常见误区
def incorrect_consistent_hashing_usage():
    """
    错误示例：一致性哈希的错误使用
    问题：没有使用虚拟节点，导致哈希分布不均匀
    """
    # 错误用法：不使用虚拟节点
    wrong_ch = ConsistentHashing(virtual_nodes=1)
    nodes = ["node1", "node2", "node3"]
    for node in nodes:
        wrong_ch.add_node(node)
    
    # 测试哈希分布
    keys = [f"key{i}" for i in range(1000)]
    node_counts = {node: 0 for node in nodes}
    for key in keys:
        node = wrong_ch.get_node(key)
        node_counts[node] += 1
    
    print("错误用法（不使用虚拟节点）的分布:")
    for node, count in node_counts.items():
        print(f"{node}: {count} 个键")
    
    # 正确用法：使用虚拟节点
    correct_ch = ConsistentHashing(virtual_nodes=100)
    for node in nodes:
        correct_ch.add_node(node)
    
    # 测试哈希分布
    node_counts = {node: 0 for node in nodes}
    for key in keys:
        node = correct_ch.get_node(key)
        node_counts[node] += 1
    
    print("\n正确用法（使用虚拟节点）的分布:")
    for node, count in node_counts.items():
        print(f"{node}: {count} 个键")

def consistent_hashing_usage_example():
    """
    一致性哈希的使用示例
    """
    # 创建一致性哈希实例
    ch = ConsistentHashing(virtual_nodes=100)
    
    # 添加节点
    nodes = ["node1", "node2", "node3", "node4"]
    for node in nodes:
        ch.add_node(node)
    
    print("初始节点:", ch.get_all_nodes())
    
    # 测试键的分布
    test_keys = ["user1", "user2", "user3", "user4", "user5"]
    print("\n键的分布:")
    for key in test_keys:
        node = ch.get_node(key)
        print(f"键 '{key}' 映射到节点 '{node}'")
    
    # 移除一个节点
    print("\n移除节点 'node3'")
    ch.remove_node("node3")
    print("剩余节点:", ch.get_all_nodes())
    
    # 测试键的重新分布
    print("\n键的重新分布:")
    for key in test_keys:
        node = ch.get_node(key)
        print(f"键 '{key}' 映射到节点 '{node}'")
    
    # 添加一个新节点
    print("\n添加节点 'node5'")
    ch.add_node("node5")
    print("当前节点:", ch.get_all_nodes())
    
    # 测试键的再次分布
    print("\n键的再次分布:")
    for key in test_keys:
        node = ch.get_node(key)
        print(f"键 '{key}' 映射到节点 '{node}'")


def main():
    """
    示例运行
    """
    print("=== 一致性哈希使用示例 ===")
    consistent_hashing_usage_example()
    
    print("\n=== 虚拟节点测试 ===")
    incorrect_consistent_hashing_usage()


if __name__ == "__main__":
    main()


"""
性能分析:
- 时间复杂度:
  - 添加节点: O(k log k)，其中 k 是虚拟节点数量
  - 移除节点: O(k log k)，其中 k 是虚拟节点数量
  - 查找节点: O(log k)，其中 k 是虚拟节点数量
  - 优点: 查找操作的时间复杂度较低，适合高频查询场景

- 空间复杂度:
  - O(k)，其中 k 是虚拟节点数量
  - 优点: 空间开销相对合理，虚拟节点数量可以根据实际情况调整

- 负载均衡:
  - 虚拟节点数量越多，负载分布越均匀
  - 但虚拟节点数量过多会增加内存使用和查找时间
  - 需要根据实际情况选择合适的虚拟节点数量

工程应用场景:
1. 分布式缓存:
   - Redis集群、Memcached集群等使用一致性哈希进行数据分片
   - 减少节点增减时的缓存失效

2. 数据库分片:
   - Cassandra、MongoDB等使用一致性哈希进行数据分片
   - 提高数据库的可扩展性

3. 负载均衡:
   - Nginx的一致性哈希负载均衡模块
   - 提高负载均衡的稳定性

4. 分布式存储:
   - Ceph、GlusterFS等使用一致性哈希进行数据分布
   - 提高存储系统的可扩展性

5. 内容分发网络 (CDN):
   - 使用一致性哈希将用户请求分配到最近的CDN节点
   - 提高内容分发的效率

架构视角总结:
- 一致性哈希在系统设计中的价值:
  - 可扩展性: 支持动态添加和移除节点，无需重新分配所有数据
  - 负载均衡: 通过虚拟节点实现更均匀的负载分布
  - 高可用性: 节点故障时，只影响部分数据，其他节点继续提供服务
  - 容错性: 可以自动将故障节点的负载转移到其他节点

- 在分布式系统中:
  - 减少数据迁移: 节点增减时，只需要迁移部分数据
  - 提高系统稳定性: 避免因节点增减导致的全局数据重分配
  - 支持水平扩展: 可以通过添加节点来线性扩展系统容量

- 在高可用系统中:
  - 实现自动故障转移: 当节点故障时，请求会自动转移到其他节点
  - 提高系统可靠性: 单个节点故障不会导致整个系统崩溃

- 注意事项:
  - 虚拟节点数量: 需要根据实际情况调整，以达到更好的负载均衡效果
  - 哈希函数选择: 需要选择分布均匀的哈希函数
  - 节点状态管理: 需要监控节点状态，及时处理故障节点

面试问法:
1. 解释一致性哈希的基本原理和实现方式
2. 一致性哈希的时间复杂度和空间复杂度分析
3. 为什么需要使用虚拟节点
4. 一致性哈希与其他负载均衡策略的区别
5. 一致性哈希在实际系统中的应用场景
6. 如何处理一致性哈希中的节点故障
7. 如何优化一致性哈希的性能
8. 一致性哈希的优缺点

延伸学习建议:
1. 学习Redis集群的一致性哈希实现
2. 了解Cassandra的一致性哈希实现
3. 实践项目：实现一个基于一致性哈希的分布式缓存系统
4. 研究一致性哈希在微服务架构中的应用
5. 学习如何在一致性哈希中实现自动故障转移
6. 了解一致性哈希的变体，如带权重的一致性哈希
"""
