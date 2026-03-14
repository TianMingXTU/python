"""
文件名: 02_lfu_cache.py
主题: LFU缓存 (Least Frequently Used Cache)

学习目标:
1. 理解LFU缓存的基本原理和实现
2. 掌握LFU缓存的核心操作和时间复杂度
3. 理解LFU缓存在系统设计中的应用

核心概念详解:
- LFU缓存: 一种缓存淘汰策略，当缓存容量达到上限时，会移除访问频率最低的项
- 访问频率: 指的是项被访问（读取或写入）的次数
- 频率桶: 用于存储相同访问频率的项，通常使用双向链表实现
- 哈希表: 用于快速查找项，时间复杂度为 O(1)

相关概念:
- 缓存: 用于存储频繁访问的数据，以提高系统性能
- 缓存命中率: 缓存中找到所需数据的比例
- 缓存淘汰策略: 当缓存满时，决定哪些数据应该被移除的策略
- 其他缓存淘汰策略: LRU (最近最少使用)、FIFO (先进先出)、ARC (自适应替换缓存)

复杂度分析:
- 时间复杂度: 所有操作（get、put）均为 O(1)
- 空间复杂度: O(capacity)，其中 capacity 是缓存的容量

工程意义:
- 在数据库系统中应用：缓存频繁访问的数据，减少磁盘IO
- 在Web服务器中应用：缓存热门资源，提高响应速度
- 在移动应用中应用：缓存频繁使用的本地数据，减少网络请求
- 在游戏开发中应用：缓存常用游戏资源，提高游戏运行流畅度

架构关联:
- 影响系统的响应时间和资源利用
- 在分布式系统中，缓存策略直接影响系统的整体性能
- 缓存设计需要考虑一致性、可用性和分区容忍性

注意:
- 这是教学实现，工业级实现可能会有更多优化
- 在实际应用中，需要考虑线程安全性和并发访问
"""

from collections import defaultdict


class LFUCache:
    """
    LFU缓存的实现
    使用哈希表和频率桶来实现
    哈希表用于快速查找项
    频率桶用于按访问频率组织项
    """
    class Node:
        """缓存节点"""
        def __init__(self, key, value):
            self.key = key
            self.value = value
            self.freq = 1  # 初始访问频率为1
            self.prev = None
            self.next = None
    
    class DoublyLinkedList:
        """双向链表，用于实现频率桶"""
        def __init__(self):
            self.head = LFUCache.Node(0, 0)  # 虚拟头节点
            self.tail = LFUCache.Node(0, 0)  # 虚拟尾节点
            self.head.next = self.tail
            self.tail.prev = self.head
            self.size = 0  # 链表大小
        
        def add_node(self, node):
            """在链表头部添加节点"""
            node.prev = self.head
            node.next = self.head.next
            self.head.next.prev = node
            self.head.next = node
            self.size += 1
        
        def remove_node(self, node):
            """从链表中移除节点"""
            node.prev.next = node.next
            node.next.prev = node.prev
            self.size -= 1
        
        def pop_tail(self):
            """移除并返回链表尾部节点"""
            if self.size == 0:
                return None
            tail_prev = self.tail.prev
            self.remove_node(tail_prev)
            return tail_prev
    
    def __init__(self, capacity):
        """
        初始化LFU缓存
        :param capacity: 缓存的容量
        """
        self.capacity = capacity
        self.size = 0
        self.min_freq = 0  # 当前最小访问频率
        self.key_node = {}  # 键到节点的映射
        self.freq_list = defaultdict(self.DoublyLinkedList)  # 频率到双向链表的映射
    
    def _update_freq(self, node):
        """
        更新节点的访问频率
        :param node: 要更新的节点
        """
        # 从原频率桶中移除节点
        old_freq = node.freq
        self.freq_list[old_freq].remove_node(node)
        
        # 如果原频率桶为空且是当前最小频率，更新最小频率
        if self.freq_list[old_freq].size == 0 and old_freq == self.min_freq:
            self.min_freq += 1
        
        # 更新节点频率并添加到新的频率桶
        node.freq += 1
        new_freq = node.freq
        self.freq_list[new_freq].add_node(node)
    
    def get(self, key):
        """
        获取缓存中的值
        :param key: 键
        :return: 对应的值，如果键不存在返回-1
        """
        if key not in self.key_node:
            return -1
        
        # 获取节点并更新频率
        node = self.key_node[key]
        self._update_freq(node)
        return node.value
    
    def put(self, key, value):
        """
        向缓存中添加或更新键值对
        :param key: 键
        :param value: 值
        """
        if self.capacity == 0:
            return
        
        if key in self.key_node:
            # 更新现有节点
            node = self.key_node[key]
            node.value = value
            self._update_freq(node)
        else:
            # 创建新节点
            if self.size >= self.capacity:
                # 移除频率最低的节点
                # 从最小频率的链表中移除尾部节点（最久未使用的）
                min_freq_list = self.freq_list[self.min_freq]
                removed_node = min_freq_list.pop_tail()
                del self.key_node[removed_node.key]
                self.size -= 1
            
            # 创建新节点，频率为1
            new_node = self.Node(key, value)
            self.key_node[key] = new_node
            self.freq_list[1].add_node(new_node)
            self.min_freq = 1  # 新节点的频率为1，所以最小频率更新为1
            self.size += 1


# 错误示例与常见误区
def incorrect_lfu_implementation():
    """
    错误示例：LFU缓存的错误实现
    问题：使用简单的计数器和列表，导致时间复杂度为 O(n)
    """
    class FaultyLFUCache:
        def __init__(self, capacity):
            self.capacity = capacity
            self.cache = {}  # 键到值的映射
            self.freq = {}  # 键到访问频率的映射
        
        def get(self, key):
            if key not in self.cache:
                return -1
            # 更新访问频率
            self.freq[key] += 1
            return self.cache[key]
        
        def put(self, key, value):
            if self.capacity == 0:
                return
            
            if key in self.cache:
                # 更新现有键值对
                self.cache[key] = value
                self.freq[key] += 1
            else:
                # 添加新键值对
                if len(self.cache) >= self.capacity:
                    # 找到频率最低的键
                    min_freq = min(self.freq.values())
                    # 找到频率最低的键中最早添加的
                    # 这里简化处理，实际应该记录插入顺序
                    for k in self.cache:
                        if self.freq[k] == min_freq:
                            del self.cache[k]
                            del self.freq[k]
                            break
                self.cache[key] = value
                self.freq[key] = 1
    
    # 测试性能
    import time
    capacity = 1000
    lfu1 = LFUCache(capacity)
    lfu2 = FaultyLFUCache(capacity)
    
    # 测试get操作
    for i in range(capacity):
        lfu1.put(i, i)
        lfu2.put(i, i)
    
    start = time.time()
    for i in range(capacity):
        lfu1.get(i)
    end = time.time()
    print(f"正确实现的get操作耗时: {end - start:.6f}秒")
    
    start = time.time()
    for i in range(capacity):
        lfu2.get(i)
    end = time.time()
    print(f"错误实现的get操作耗时: {end - start:.6f}秒")

def lfu_cache_usage_example():
    """
    LFU缓存的使用示例
    """
    # 创建容量为2的LFU缓存
    lfu = LFUCache(2)
    
    # 测试put操作
    lfu.put(1, 1)
    print("添加键1，值1")
    
    lfu.put(2, 2)
    print("添加键2，值2")
    
    # 测试get操作，键1的频率变为2
    print(f"获取键1的值: {lfu.get(1)}")  # 应该返回1
    
    # 添加新键，会移除频率最低的键2（频率为1）
    lfu.put(3, 3)
    print("添加键3，值3")
    
    # 测试键2是否被移除
    print(f"获取键2的值: {lfu.get(2)}")  # 应该返回-1
    
    # 测试键1和键3的频率
    print(f"获取键1的值: {lfu.get(1)}")  # 应该返回1，频率变为3
    print(f"获取键3的值: {lfu.get(3)}")  # 应该返回3，频率变为2
    
    # 添加新键，会移除频率最低的键3（频率为2）
    lfu.put(4, 4)
    print("添加键4，值4")
    
    # 测试键3是否被移除
    print(f"获取键3的值: {lfu.get(3)}")  # 应该返回-1
    print(f"获取键1的值: {lfu.get(1)}")  # 应该返回1
    print(f"获取键4的值: {lfu.get(4)}")  # 应该返回4


def main():
    """
    示例运行
    """
    print("=== LFU缓存使用示例 ===")
    lfu_cache_usage_example()
    
    print("\n=== 性能测试 ===")
    incorrect_lfu_implementation()


if __name__ == "__main__":
    main()


"""
性能分析:
- 基于频率桶和哈希表的实现:
  - 时间复杂度: 所有操作均为 O(1)
  - 空间复杂度: O(capacity)
  - 优点: 实现了真正的LFU策略，时间复杂度最优
  - 缺点: 实现相对复杂

- 错误实现（基于简单计数器）:
  - 时间复杂度: get操作 O(1)，put操作 O(n)
  - 空间复杂度: O(capacity)
  - 缺点: 当缓存容量较大时，put操作的性能会显著下降

工程应用场景:
1. 数据库缓存:
   - 缓存频繁查询的数据，减少数据库负载
   - 应用于Redis、Memcached等缓存系统

2. Web服务器缓存:
   - 缓存热门页面和资源，提高响应速度
   - 应用于Nginx、Apache等Web服务器

3. 移动应用缓存:
   - 缓存频繁使用的本地数据，减少网络请求
   - 应用于移动应用的本地存储

4. 游戏开发缓存:
   - 缓存常用游戏资源，提高游戏运行流畅度
   - 应用于游戏引擎的资源管理

5. 内容分发网络 (CDN):
   - 缓存热门内容，减少源服务器负载
   - 提高用户访问速度

架构视角总结:
- LFU缓存在系统设计中的价值:
  - 更合理的缓存淘汰: 基于访问频率，更符合实际使用场景
  - 提高缓存命中率: 保留真正频繁使用的数据
  - 适用于访问模式相对稳定的场景

- 在分布式系统中:
  - 缓存一致性: 需要考虑多节点间的缓存同步
  - 缓存失效策略: 需要设计合理的缓存过期机制
  - 缓存预热: 系统启动时预先加载热点数据

- 在高并发系统中:
  - 线程安全: 需要考虑并发访问的安全性
  - 锁竞争: 需要减少锁的粒度，提高并发性能
  - 内存管理: 需要监控缓存大小，避免内存溢出

- 注意事项:
  - 缓存容量: 需要根据系统内存和业务需求设置合理的容量
  - 缓存键设计: 需要设计合理的缓存键，避免冲突
  - 缓存失效: 需要考虑缓存数据的时效性，避免使用过期数据
  - 冷启动问题: 系统启动时，所有数据的访问频率都很低，可能导致缓存效果不佳

面试问法:
1. 解释LFU缓存的基本原理和实现方式
2. LFU缓存的时间复杂度和空间复杂度分析
3. 如何用频率桶和哈希表实现LFU缓存
4. LFU缓存与LRU缓存的区别和适用场景
5. LFU缓存在实际系统中的应用场景
6. 如何处理LFU缓存的并发访问问题
7. 如何优化LFU缓存的性能
8. LFU缓存的局限性和解决方案

延伸学习建议:
1. 学习ARC (Adaptive Replacement Cache) 缓存的实现
2. 了解Redis等缓存系统的实现原理
3. 实践项目：实现一个分布式LFU缓存系统
4. 研究缓存一致性协议和缓存失效策略
5. 学习如何在微服务架构中设计缓存策略
6. 了解缓存预热和缓存穿透、缓存击穿、缓存雪崩等问题的解决方案
"""
