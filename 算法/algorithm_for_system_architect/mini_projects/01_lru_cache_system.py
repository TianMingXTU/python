"""
文件名: 01_lru_cache_system.py
主题: LRU 缓存系统

学习目标:
1. 理解 LRU 缓存的工作原理
2. 掌握 LRU 缓存的实现方法
3. 理解 LRU 缓存在系统设计中的应用

核心概念详解:
- LRU (Least Recently Used): 最近最少使用算法，当缓存空间不足时，优先淘汰最久未使用的元素
- 缓存命中率: 缓存命中次数与总访问次数的比值
- 缓存淘汰策略: 当缓存空间不足时，决定哪些元素被淘汰的策略
- 双向链表: 用于维护元素的访问顺序
- 哈希表: 用于快速查找元素

相关概念:
- LFU (Least Frequently Used): 最少频率使用算法
- FIFO (First In First Out): 先进先出算法
- 缓存穿透: 请求不存在的数据，导致请求直接到达后端
- 缓存雪崩: 缓存同时失效，导致大量请求到达后端
- 缓存击穿: 热点数据失效，导致大量请求到达后端

复杂度分析:
- 时间复杂度: 插入、删除、查找操作均为 O(1)
- 空间复杂度: O(n)，其中 n 是缓存容量
- 最坏情况: 与平均情况相同，均为 O(1)

工程意义:
- 在内存缓存系统中用于提高数据访问速度
- 在数据库查询中用于缓存热点数据
- 在Web服务器中用于缓存静态资源
- 在API网关中用于缓存API响应

架构关联:
- 它如何影响系统性能: 提高数据访问速度，减少后端负载
- 它如何影响系统扩展性: 可以通过增加缓存容量来提高系统处理能力
- 它如何影响系统稳定性: 减少后端系统的峰值压力

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异: 工业级实现可能会使用更高效的数据结构和并发控制
"""

from collections import OrderedDict

class LRUCache:
    """
    LRU 缓存实现
    
    特性:
    - 支持固定容量
    - 支持 O(1) 时间复杂度的插入、删除、查找操作
    - 支持最近最少使用淘汰策略
    """
    
    def __init__(self, capacity):
        """
        初始化 LRU 缓存
        
        参数:
        - capacity: 缓存容量
        """
        self.capacity = capacity
        self.cache = OrderedDict()  # 使用 OrderedDict 来维护访问顺序
    
    def get(self, key):
        """
        获取缓存中的值
        
        参数:
        - key: 键
        
        返回:
        - 对应的值，如果键不存在返回 -1
        """
        if key not in self.cache:
            return -1
        
        # 将访问的键移到末尾，表示最近使用
        self.cache.move_to_end(key)
        return self.cache[key]
    
    def put(self, key, value):
        """
        向缓存中添加或更新值
        
        参数:
        - key: 键
        - value: 值
        """
        if key in self.cache:
            # 如果键存在，更新值并移到末尾
            self.cache[key] = value
            self.cache.move_to_end(key)
        else:
            # 如果键不存在，添加到末尾
            self.cache[key] = value
            # 如果超过容量，删除最前面的键（最久未使用）
            if len(self.cache) > self.capacity:
                self.cache.popitem(last=False)
    
    def size(self):
        """
        获取缓存大小
        
        返回:
        - 缓存中的元素数量
        """
        return len(self.cache)
    
    def clear(self):
        """
        清空缓存
        """
        self.cache.clear()


class LRUCacheWithDoublyLinkedList:
    """
    使用双向链表和哈希表实现的 LRU 缓存
    
    特性:
    - 支持固定容量
    - 支持 O(1) 时间复杂度的插入、删除、查找操作
    - 支持最近最少使用淘汰策略
    """
    
    class Node:
        """
        双向链表节点
        """
        def __init__(self, key, value):
            self.key = key
            self.value = value
            self.prev = None
            self.next = None
    
    def __init__(self, capacity):
        """
        初始化 LRU 缓存
        
        参数:
        - capacity: 缓存容量
        """
        self.capacity = capacity
        self.cache = {}  # 哈希表，用于快速查找
        
        # 虚拟头尾节点，简化边界处理
        self.head = self.Node(0, 0)
        self.tail = self.Node(0, 0)
        self.head.next = self.tail
        self.tail.prev = self.head
    
    def _add_node(self, node):
        """
        在链表末尾添加节点
        
        参数:
        - node: 要添加的节点
        """
        # 添加到尾节点前面
        node.prev = self.tail.prev
        node.next = self.tail
        self.tail.prev.next = node
        self.tail.prev = node
    
    def _remove_node(self, node):
        """
        从链表中移除节点
        
        参数:
        - node: 要移除的节点
        """
        node.prev.next = node.next
        node.next.prev = node.prev
    
    def _move_to_end(self, node):
        """
        将节点移到链表末尾
        
        参数:
        - node: 要移动的节点
        """
        self._remove_node(node)
        self._add_node(node)
    
    def get(self, key):
        """
        获取缓存中的值
        
        参数:
        - key: 键
        
        返回:
        - 对应的值，如果键不存在返回 -1
        """
        if key not in self.cache:
            return -1
        
        # 获取节点并移到末尾
        node = self.cache[key]
        self._move_to_end(node)
        return node.value
    
    def put(self, key, value):
        """
        向缓存中添加或更新值
        
        参数:
        - key: 键
        - value: 值
        """
        if key in self.cache:
            # 如果键存在，更新值并移到末尾
            node = self.cache[key]
            node.value = value
            self._move_to_end(node)
        else:
            # 如果键不存在，创建新节点并添加到末尾
            node = self.Node(key, value)
            self.cache[key] = node
            self._add_node(node)
            
            # 如果超过容量，删除头节点后面的节点（最久未使用）
            if len(self.cache) > self.capacity:
                # 获取头节点后面的节点
                lru_node = self.head.next
                self._remove_node(lru_node)
                del self.cache[lru_node.key]
    
    def size(self):
        """
        获取缓存大小
        
        返回:
        - 缓存中的元素数量
        """
        return len(self.cache)
    
    def clear(self):
        """
        清空缓存
        """
        self.cache.clear()
        self.head.next = self.tail
        self.tail.prev = self.head


# 错误示例
class BuggyLRUCache:
    """
    有问题的 LRU 缓存实现
    
    问题:
    1. 使用列表存储元素，导致查找和删除操作的时间复杂度为 O(n)
    2. 实现逻辑错误，无法正确维护最近使用顺序
    """
    
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = []  # 错误：使用列表存储，查找和删除时间复杂度为 O(n)
    
    def get(self, key):
        # 错误：线性搜索，时间复杂度 O(n)
        for i, (k, v) in enumerate(self.cache):
            if k == key:
                # 错误：没有将访问的元素移到末尾
                return v
        return -1
    
    def put(self, key, value):
        # 错误：线性搜索，时间复杂度 O(n)
        for i, (k, v) in enumerate(self.cache):
            if k == key:
                self.cache[i] = (key, value)
                return
        
        # 错误：直接添加到末尾，没有维护访问顺序
        self.cache.append((key, value))
        if len(self.cache) > self.capacity:
            # 错误：删除第一个元素，可能不是最久未使用的
            self.cache.pop(0)


# 示例运行
if __name__ == "__main__":
    print("=== LRU 缓存系统示例 ===")
    
    # 使用 OrderedDict 实现的 LRU 缓存
    print("\n1. 使用 OrderedDict 实现的 LRU 缓存:")
    lru1 = LRUCache(capacity=2)
    
    lru1.put(1, 1)
    lru1.put(2, 2)
    print(f"get(1): {lru1.get(1)}")  # 应该返回 1
    
    lru1.put(3, 3)  # 淘汰 2
    print(f"get(2): {lru1.get(2)}")  # 应该返回 -1
    
    lru1.put(4, 4)  # 淘汰 1
    print(f"get(1): {lru1.get(1)}")  # 应该返回 -1
    print(f"get(3): {lru1.get(3)}")  # 应该返回 3
    print(f"get(4): {lru1.get(4)}")  # 应该返回 4
    
    # 使用双向链表和哈希表实现的 LRU 缓存
    print("\n2. 使用双向链表和哈希表实现的 LRU 缓存:")
    lru2 = LRUCacheWithDoublyLinkedList(capacity=2)
    
    lru2.put(1, 1)
    lru2.put(2, 2)
    print(f"get(1): {lru2.get(1)}")  # 应该返回 1
    
    lru2.put(3, 3)  # 淘汰 2
    print(f"get(2): {lru2.get(2)}")  # 应该返回 -1
    
    lru2.put(4, 4)  # 淘汰 1
    print(f"get(1): {lru2.get(1)}")  # 应该返回 -1
    print(f"get(3): {lru2.get(3)}")  # 应该返回 3
    print(f"get(4): {lru2.get(4)}")  # 应该返回 4
    
    # 示例：Web 服务器缓存
    print("\n3. Web 服务器缓存示例:")
    
    class WebServerCache:
        def __init__(self, cache_size=100):
            self.cache = LRUCache(capacity=cache_size)
            self.hit_count = 0
            self.total_count = 0
        
        def get_page(self, url):
            self.total_count += 1
            # 尝试从缓存获取
            content = self.cache.get(url)
            if content != -1:
                self.hit_count += 1
                print(f"缓存命中: {url}")
                return content
            
            # 缓存未命中，模拟从数据库获取
            print(f"缓存未命中: {url}，从数据库获取")
            content = f"Content of {url}"
            # 存入缓存
            self.cache.put(url, content)
            return content
        
        def get_hit_rate(self):
            if self.total_count == 0:
                return 0
            return self.hit_count / self.total_count
    
    # 创建缓存实例
    server_cache = WebServerCache(cache_size=3)
    
    # 模拟请求
    urls = ["/home", "/about", "/contact", "/home", "/products", "/about", "/home"]
    for url in urls:
        server_cache.get_page(url)
    
    # 计算命中率
    print(f"\n缓存命中率: {server_cache.get_hit_rate():.2f}")


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    
    # 测试不同容量的 LRU 缓存性能
    capacities = [100, 1000, 10000]
    operations = 100000
    
    for capacity in capacities:
        print(f"\n测试容量为 {capacity} 的 LRU 缓存性能:")
        
        # 测试 OrderedDict 实现
        lru1 = LRUCache(capacity=capacity)
        start_time = time.time()
        
        for i in range(operations):
            key = i % (capacity * 2)
            if i % 2 == 0:
                lru1.put(key, f"value_{key}")
            else:
                lru1.get(key)
        
        time1 = time.time() - start_time
        print(f"OrderedDict 实现耗时: {time1:.4f} 秒")
        
        # 测试双向链表和哈希表实现
        lru2 = LRUCacheWithDoublyLinkedList(capacity=capacity)
        start_time = time.time()
        
        for i in range(operations):
            key = i % (capacity * 2)
            if i % 2 == 0:
                lru2.put(key, f"value_{key}")
            else:
                lru2.get(key)
        
        time2 = time.time() - start_time
        print(f"双向链表实现耗时: {time2:.4f} 秒")


# 架构视角总结
"""
LRU 缓存系统在系统架构中的应用：

1. 内存缓存：
   - 提高数据访问速度，减少磁盘 I/O
   - 存储热点数据，提高系统响应速度

2. Web 服务器：
   - 缓存静态资源，减少网络传输
   - 缓存 API 响应，提高 API 性能

3. 数据库：
   - 缓存查询结果，减少数据库负载
   - 提高数据库查询速度

4. API 网关：
   - 缓存 API 响应，减少后端服务负载
   - 提高 API 网关的处理能力

5. 分布式系统：
   - 作为本地缓存，减少网络请求
   - 提高分布式系统的响应速度

设计考虑因素：
- 缓存容量：根据系统内存和业务需求确定
- 缓存键设计：选择合适的键，避免缓存键冲突
- 缓存过期策略：结合 TTL 策略，避免缓存数据过期
- 并发控制：在多线程环境中需要考虑并发访问
- 缓存监控：监控缓存命中率，及时调整缓存策略
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是 LRU 缓存？它的工作原理是什么？
2. 如何实现一个 LRU 缓存？
3. LRU 缓存的时间复杂度和空间复杂度是多少？
4. LRU 与 LFU、FIFO 等缓存淘汰策略有什么区别？
5. 如何处理 LRU 缓存的并发访问？
6. LRU 缓存在系统设计中的应用场景有哪些？
7. 如何优化 LRU 缓存的性能？
8. 如何处理缓存穿透、缓存雪崩和缓存击穿问题？
9. 工业级 LRU 缓存实现与教学实现有什么区别？
10. 如何选择合适的缓存容量？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习 Redis 中的缓存实现
2. 研究分布式缓存系统，如 Memcached
3. 了解缓存一致性问题及解决方案
4. 学习如何设计缓存键和缓存策略
5. 研究缓存监控和性能优化
6. 学习如何处理缓存与数据库的同步
7. 了解 CDN 缓存的工作原理
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
