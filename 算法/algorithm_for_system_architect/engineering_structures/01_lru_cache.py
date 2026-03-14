"""
文件名: 01_lru_cache.py
主题: LRU缓存 (Least Recently Used Cache)

学习目标:
1. 理解LRU缓存的基本原理和实现
2. 掌握LRU缓存的核心操作和时间复杂度
3. 理解LRU缓存在系统设计中的应用

核心概念详解:
- LRU缓存: 一种缓存淘汰策略，当缓存容量达到上限时，会移除最久未使用的项
- 最近使用: 指的是最近被访问（读取或写入）的项
- 双链表: 用于维护项的访问顺序，最近使用的项放在链表头部，最久未使用的项放在链表尾部
- 哈希表: 用于快速查找项，时间复杂度为 O(1)

相关概念:
- 缓存: 用于存储频繁访问的数据，以提高系统性能
- 缓存命中率: 缓存中找到所需数据的比例
- 缓存淘汰策略: 当缓存满时，决定哪些数据应该被移除的策略
- 其他缓存淘汰策略: FIFO (先进先出)、LFU (最不经常使用)、ARC (自适应替换缓存)

复杂度分析:
- 时间复杂度: 所有操作（get、put）均为 O(1)
- 空间复杂度: O(capacity)，其中 capacity 是缓存的容量

工程意义:
- 在数据库系统中应用：缓存热点数据，减少磁盘IO
- 在Web服务器中应用：缓存HTTP响应，减少重复计算
- 在操作系统中应用：缓存文件系统数据，提高文件访问速度
- 在移动应用中应用：缓存网络请求结果，减少网络流量

架构关联:
- 影响系统的响应时间和吞吐量
- 在分布式系统中，缓存策略直接影响系统的整体性能
- 缓存设计需要考虑一致性、可用性和分区容忍性

注意:
- 这是教学实现，工业级实现可能会有更多优化
- 在实际应用中，需要考虑线程安全性和并发访问
"""

from collections import OrderedDict


class LRUCache:
    """
    LRU缓存的实现
    使用OrderedDict来实现，OrderedDict会记住键的插入顺序
    当访问一个键时，将其移到字典的末尾（最近使用）
    当缓存满时，移除字典开头的键（最久未使用）
    """
    def __init__(self, capacity):
        """
        初始化LRU缓存
        :param capacity: 缓存的容量
        """
        self.capacity = capacity
        self.cache = OrderedDict()
    
    def get(self, key):
        """
        获取缓存中的值
        :param key: 键
        :return: 对应的值，如果键不存在返回-1
        """
        if key not in self.cache:
            return -1
        
        # 将访问的键移到末尾（标记为最近使用）
        value = self.cache.pop(key)
        self.cache[key] = value
        return value
    
    def put(self, key, value):
        """
        向缓存中添加或更新键值对
        :param key: 键
        :param value: 值
        """
        # 如果键已存在，先移除它
        if key in self.cache:
            self.cache.pop(key)
        # 如果缓存已满，移除最久未使用的键（字典开头）
        elif len(self.cache) >= self.capacity:
            self.cache.popitem(last=False)  # last=False 表示FIFO顺序，即移除最早插入的
        
        # 将新键值对添加到字典末尾（标记为最近使用）
        self.cache[key] = value


class LRUCacheDoubleLinkedList:
    """
    LRU缓存的双链表实现
    更接近工业级实现，使用双链表和哈希表的组合
    """
    class Node:
        """双链表节点"""
        def __init__(self, key, value):
            self.key = key
            self.value = value
            self.prev = None
            self.next = None
    
    def __init__(self, capacity):
        """
        初始化LRU缓存
        :param capacity: 缓存的容量
        """
        self.capacity = capacity
        self.size = 0
        # 哈希表用于快速查找
        self.cache = {}
        # 虚拟头尾节点，简化边界处理
        self.head = self.Node(0, 0)
        self.tail = self.Node(0, 0)
        self.head.next = self.tail
        self.tail.prev = self.head
    
    def _add_node(self, node):
        """
        在链表头部添加节点（最近使用）
        :param node: 要添加的节点
        """
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node
    
    def _remove_node(self, node):
        """
        从链表中移除节点
        :param node: 要移除的节点
        """
        prev = node.prev
        new = node.next
        prev.next = new
        new.prev = prev
    
    def _move_to_head(self, node):
        """
        将节点移到链表头部（标记为最近使用）
        :param node: 要移动的节点
        """
        self._remove_node(node)
        self._add_node(node)
    
    def _pop_tail(self):
        """
        移除链表尾部节点（最久未使用）
        :return: 被移除的节点
        """
        res = self.tail.prev
        self._remove_node(res)
        return res
    
    def get(self, key):
        """
        获取缓存中的值
        :param key: 键
        :return: 对应的值，如果键不存在返回-1
        """
        if key not in self.cache:
            return -1
        
        # 获取节点并移到头部
        node = self.cache[key]
        self._move_to_head(node)
        return node.value
    
    def put(self, key, value):
        """
        向缓存中添加或更新键值对
        :param key: 键
        :param value: 值
        """
        if key in self.cache:
            # 更新现有节点
            node = self.cache[key]
            node.value = value
            self._move_to_head(node)
        else:
            # 创建新节点
            new_node = self.Node(key, value)
            self.cache[key] = new_node
            self._add_node(new_node)
            self.size += 1
            
            # 如果超出容量，移除最久未使用的节点
            if self.size > self.capacity:
                tail = self._pop_tail()
                del self.cache[tail.key]
                self.size -= 1


# 错误示例与常见误区
def incorrect_lru_implementation():
    """
    错误示例：LRU缓存的错误实现
    问题：使用列表来维护访问顺序，导致时间复杂度为 O(n)
    """
    class FaultyLRUCache:
        def __init__(self, capacity):
            self.capacity = capacity
            self.cache = {}
            self.order = []  # 用于维护访问顺序
        
        def get(self, key):
            if key not in self.cache:
                return -1
            # 移除旧位置，添加到末尾
            self.order.remove(key)  # O(n)
            self.order.append(key)  # O(1)
            return self.cache[key]
        
        def put(self, key, value):
            if key in self.cache:
                # 更新值和位置
                self.cache[key] = value
                self.order.remove(key)  # O(n)
                self.order.append(key)  # O(1)
            else:
                # 添加新键值对
                if len(self.cache) >= self.capacity:
                    # 移除最久未使用的键
                    oldest = self.order.pop(0)  # O(n)
                    del self.cache[oldest]
                self.cache[key] = value
                self.order.append(key)  # O(1)
    
    # 测试性能
    import time
    capacity = 1000
    lru1 = LRUCache(capacity)
    lru2 = FaultyLRUCache(capacity)
    
    # 测试get操作
    for i in range(capacity):
        lru1.put(i, i)
        lru2.put(i, i)
    
    start = time.time()
    for i in range(capacity):
        lru1.get(i)
    end = time.time()
    print(f"正确实现的get操作耗时: {end - start:.6f}秒")
    
    start = time.time()
    for i in range(capacity):
        lru2.get(i)
    end = time.time()
    print(f"错误实现的get操作耗时: {end - start:.6f}秒")

def lru_cache_usage_example():
    """
    LRU缓存的使用示例
    """
    # 创建容量为2的LRU缓存
    lru = LRUCache(2)
    
    # 测试put操作
    lru.put(1, 1)
    print(f"缓存状态: {dict(lru.cache)}")  # 应该是 {1: 1}
    
    lru.put(2, 2)
    print(f"缓存状态: {dict(lru.cache)}")  # 应该是 {1: 1, 2: 2}
    
    # 测试get操作，会将1标记为最近使用
    print(f"获取键1的值: {lru.get(1)}")  # 应该返回1
    print(f"缓存状态: {dict(lru.cache)}")  # 应该是 {2: 2, 1: 1}
    
    # 添加新键，会移除最久未使用的键2
    lru.put(3, 3)
    print(f"缓存状态: {dict(lru.cache)}")  # 应该是 {1: 1, 3: 3}
    
    # 测试键2是否被移除
    print(f"获取键2的值: {lru.get(2)}")  # 应该返回-1
    
    # 添加新键，会移除最久未使用的键1
    lru.put(4, 4)
    print(f"缓存状态: {dict(lru.cache)}")  # 应该是 {3: 3, 4: 4}
    
    # 测试键1是否被移除
    print(f"获取键1的值: {lru.get(1)}")  # 应该返回-1
    print(f"获取键3的值: {lru.get(3)}")  # 应该返回3
    print(f"获取键4的值: {lru.get(4)}")  # 应该返回4


def main():
    """
    示例运行
    """
    print("=== LRU缓存使用示例 ===")
    lru_cache_usage_example()
    
    print("\n=== 性能测试 ===")
    incorrect_lru_implementation()
    
    print("\n=== 双链表实现测试 ===")
    lru = LRUCacheDoubleLinkedList(2)
    lru.put(1, 1)
    lru.put(2, 2)
    print(f"获取键1的值: {lru.get(1)}")  # 应该返回1
    lru.put(3, 3)
    print(f"获取键2的值: {lru.get(2)}")  # 应该返回-1
    lru.put(4, 4)
    print(f"获取键1的值: {lru.get(1)}")  # 应该返回-1
    print(f"获取键3的值: {lru.get(3)}")  # 应该返回3
    print(f"获取键4的值: {lru.get(4)}")  # 应该返回4


if __name__ == "__main__":
    main()


"""
性能分析:
- 基于OrderedDict的实现:
  - 时间复杂度: 所有操作均为 O(1)
  - 空间复杂度: O(capacity)
  - 优点: 实现简单，代码清晰
  - 缺点: 依赖Python的OrderedDict实现

- 基于双链表和哈希表的实现:
  - 时间复杂度: 所有操作均为 O(1)
  - 空间复杂度: O(capacity)
  - 优点: 不依赖特定数据结构，更接近工业级实现
  - 缺点: 实现相对复杂

- 错误实现（基于列表）:
  - 时间复杂度: get和put操作均为 O(n)
  - 空间复杂度: O(capacity)
  - 缺点: 当缓存容量较大时，性能会显著下降

工程应用场景:
1. 数据库缓存:
   - 缓存热点数据，减少数据库查询
   - 应用于Redis、Memcached等缓存系统

2. Web服务器缓存:
   - 缓存HTTP响应，减少重复计算
   - 应用于Nginx、Apache等Web服务器

3. 操作系统缓存:
   - 缓存文件系统数据，提高文件访问速度
   - 应用于操作系统的页缓存

4. 移动应用缓存:
   - 缓存网络请求结果，减少网络流量
   - 应用于移动应用的本地缓存

5. 游戏开发缓存:
   - 缓存游戏资源，提高游戏加载速度
   - 应用于游戏引擎的资源管理

架构视角总结:
- LRU缓存在系统设计中的价值:
  - 提高系统响应速度: 缓存热点数据，减少IO操作
  - 降低系统负载: 减少对后端服务的请求
  - 提高用户体验: 减少页面加载时间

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

面试问法:
1. 解释LRU缓存的基本原理和实现方式
2. LRU缓存的时间复杂度和空间复杂度分析
3. 如何用双链表和哈希表实现LRU缓存
4. LRU缓存与其他缓存淘汰策略的区别
5. LRU缓存在实际系统中的应用场景
6. 如何处理LRU缓存的并发访问问题
7. 如何优化LRU缓存的性能
8. LRU缓存的局限性和解决方案

延伸学习建议:
1. 学习LFU (Least Frequently Used) 缓存的实现
2. 学习ARC (Adaptive Replacement Cache) 缓存的实现
3. 了解Redis等缓存系统的实现原理
4. 实践项目：实现一个分布式LRU缓存系统
5. 研究缓存一致性协议和缓存失效策略
6. 学习如何在微服务架构中设计缓存策略
"""
