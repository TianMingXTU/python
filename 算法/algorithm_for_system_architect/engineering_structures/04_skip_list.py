"""
文件名: 04_skip_list.py
主题: Skip List（跳表）

学习目标:
1. 理解Skip List的基本原理和实现
2. 掌握Skip List的核心操作和时间复杂度
3. 理解Skip List在系统设计中的应用

核心概念详解:
- Skip List: 一种概率型数据结构，通过维护多层链表来加速查找过程
- 层: Skip List由多层链表组成，每一层都是下一层的子集
- 跳表节点: 每个节点包含多个指针，指向不同层的下一个节点
- 概率性插入: 通过随机算法决定新节点的层数

相关概念:
- 链表: Skip List的基础数据结构
- 二分查找: Skip List的查找过程类似于二分查找
- 平衡树: Skip List可以看作是平衡树的一种替代方案
- 时间复杂度: 查找、插入、删除操作的平均时间复杂度均为 O(log n)

复杂度分析:
- 时间复杂度: 查找、插入、删除操作的平均时间复杂度均为 O(log n)
- 空间复杂度: 平均空间复杂度为 O(n)，其中 n 是元素数量
- 最坏情况: 查找操作的最坏时间复杂度为 O(n)

工程意义:
- 在数据库系统中应用：如LevelDB、RocksDB等使用Skip List作为底层数据结构
- 在内存数据库中应用：如Redis中的有序集合使用Skip List实现
- 在范围查询中应用：Skip List可以高效地进行范围查询
- 在并发系统中应用：Skip List的并发实现相对简单

架构关联:
- 影响系统的查询性能和内存使用
- 在分布式系统中，Skip List可以用于实现分布式索引
- 在实时系统中，Skip List的插入和删除操作不会导致全局重平衡

注意:
- 这是教学实现，工业级实现可能会有更多优化
- Skip List的性能依赖于随机层数生成的质量
"""

import random


class SkipListNode:
    """
    跳表节点
    """
    def __init__(self, key, value, level):
        """
        初始化跳表节点
        :param key: 节点的键
        :param value: 节点的值
        :param level: 节点的层数
        """
        self.key = key
        self.value = value
        # 每个节点有level个指针，指向不同层的下一个节点
        self.forward = [None] * level


class SkipList:
    """
    跳表的实现
    """
    def __init__(self, max_level=16, p=0.5):
        """
        初始化跳表
        :param max_level: 最大层数
        :param p: 晋升概率
        """
        self.max_level = max_level  # 跳表的最大层数
        self.p = p  # 节点晋升的概率
        self.level = 1  # 当前跳表的层数
        # 头节点，键为负无穷，值为None
        self.header = SkipListNode(float('-inf'), None, max_level)
    
    def _random_level(self):
        """
        随机生成节点的层数
        :return: 节点的层数
        """
        level = 1
        # 以概率p晋升到更高层
        while random.random() < self.p and level < self.max_level:
            level += 1
        return level
    
    def search(self, key):
        """
        查找键对应的值
        :param key: 要查找的键
        :return: 键对应的值，如果键不存在返回None
        """
        current = self.header
        # 从最高层开始查找
        for i in range(self.level - 1, -1, -1):
            # 在当前层向右查找，直到找到大于等于key的节点
            while current.forward[i] and current.forward[i].key < key:
                current = current.forward[i]
        # 移动到下一个节点，检查是否是目标键
        current = current.forward[0]
        if current and current.key == key:
            return current.value
        return None
    
    def insert(self, key, value):
        """
        插入键值对
        :param key: 键
        :param value: 值
        """
        # 用于记录每一层的前驱节点
        update = [None] * self.max_level
        current = self.header
        
        # 从最高层开始查找，记录每一层的前驱节点
        for i in range(self.level - 1, -1, -1):
            while current.forward[i] and current.forward[i].key < key:
                current = current.forward[i]
            update[i] = current
        
        # 移动到下一个节点，检查键是否已存在
        current = current.forward[0]
        if current and current.key == key:
            # 更新已存在的键的值
            current.value = value
            return
        
        # 生成新节点的层数
        new_level = self._random_level()
        
        # 如果新节点的层数大于当前跳表的层数，更新跳表的层数
        if new_level > self.level:
            for i in range(self.level, new_level):
                update[i] = self.header
            self.level = new_level
        
        # 创建新节点
        new_node = SkipListNode(key, value, new_level)
        
        # 插入新节点到每一层
        for i in range(new_level):
            new_node.forward[i] = update[i].forward[i]
            update[i].forward[i] = new_node
    
    def delete(self, key):
        """
        删除键值对
        :param key: 要删除的键
        :return: True表示删除成功，False表示键不存在
        """
        # 用于记录每一层的前驱节点
        update = [None] * self.max_level
        current = self.header
        
        # 从最高层开始查找，记录每一层的前驱节点
        for i in range(self.level - 1, -1, -1):
            while current.forward[i] and current.forward[i].key < key:
                current = current.forward[i]
            update[i] = current
        
        # 移动到下一个节点，检查键是否存在
        current = current.forward[0]
        if not current or current.key != key:
            return False
        
        # 从每一层删除节点
        for i in range(self.level):
            if update[i].forward[i] != current:
                break
            update[i].forward[i] = current.forward[i]
        
        # 更新跳表的层数
        while self.level > 1 and not self.header.forward[self.level - 1]:
            self.level -= 1
        
        return True
    
    def display(self):
        """
        显示跳表的结构
        """
        for i in range(self.level - 1, -1, -1):
            print(f"Level {i}: ", end="")
            current = self.header.forward[i]
            while current:
                print(f"({current.key}, {current.value}) -> ", end="")
                current = current.forward[i]
            print("None")


# 错误示例与常见误区
def incorrect_skip_list_usage():
    """
    错误示例：Skip List的错误使用
    问题：没有理解Skip List的概率性本质，期望确定性的性能
    """
    # 创建跳表
    sl = SkipList()
    
    # 插入大量元素
    for i in range(1000):
        sl.insert(i, f"value{i}")
    
    # 测试查找性能
    import time
    start = time.time()
    for i in range(1000):
        sl.search(i)
    end = time.time()
    print(f"查找1000个元素的耗时: {end - start:.6f}秒")
    
    # 错误期望：每次运行的性能都完全相同
    # 实际情况：由于Skip List的概率性，每次运行的性能可能会有轻微差异
    print("注意：Skip List的性能是概率性的，每次运行可能会有轻微差异")

def skip_list_usage_example():
    """
    Skip List的使用示例
    """
    # 创建跳表
    sl = SkipList()
    
    # 插入元素
    sl.insert(3, "value3")
    sl.insert(6, "value6")
    sl.insert(7, "value7")
    sl.insert(9, "value9")
    sl.insert(12, "value12")
    sl.insert(19, "value19")
    sl.insert(17, "value17")
    sl.insert(26, "value26")
    sl.insert(21, "value21")
    sl.insert(25, "value25")
    
    # 显示跳表结构
    print("跳表结构:")
    sl.display()
    
    # 测试查找
    print("\n测试查找:")
    print(f"查找键3: {sl.search(3)}")  # 应该返回"value3"
    print(f"查找键10: {sl.search(10)}")  # 应该返回None
    print(f"查找键17: {sl.search(17)}")  # 应该返回"value17"
    
    # 测试删除
    print("\n测试删除:")
    print(f"删除键3: {sl.delete(3)}")  # 应该返回True
    print(f"删除键10: {sl.delete(10)}")  # 应该返回False
    
    # 显示删除后的跳表结构
    print("\n删除后的跳表结构:")
    sl.display()
    
    # 测试更新
    print("\n测试更新:")
    sl.insert(17, "updated_value17")
    print(f"查找键17: {sl.search(17)}")  # 应该返回"updated_value17"


def main():
    """
    示例运行
    """
    print("=== Skip List使用示例 ===")
    skip_list_usage_example()
    
    print("\n=== 性能测试 ===")
    incorrect_skip_list_usage()


if __name__ == "__main__":
    main()


"""
性能分析:
- 时间复杂度:
  - 查找操作: 平均 O(log n)，最坏 O(n)
  - 插入操作: 平均 O(log n)，最坏 O(n)
  - 删除操作: 平均 O(log n)，最坏 O(n)
  - 优点: 平均时间复杂度与平衡树相当，但实现更简单

- 空间复杂度:
  - 平均 O(n)，其中 n 是元素数量
  - 具体来说，空间复杂度约为 O(n log n)，因为每个元素平均有 log n 个指针
  - 优点: 空间开销相对合理，比平衡树的空间开销小

- 并发性能:
  -  Skip List的并发实现相对简单，因为插入和删除操作只影响局部节点
  - 相比平衡树，Skip List的并发控制更容易实现

工程应用场景:
1. 数据库系统:
   - LevelDB、RocksDB等使用Skip List作为底层数据结构
   - 用于存储键值对，支持高效的范围查询

2. 内存数据库:
   - Redis中的有序集合使用Skip List实现
   - 支持按分数排序和范围查询

3. 范围查询:
   - 高效地进行范围查询，如查找某个区间内的所有元素
   - 应用于需要范围查询的场景，如时间序列数据

4. 并发系统:
   - Skip List的并发实现相对简单
   - 应用于需要高并发读写的场景

5. 网络路由:
   - 用于路由表的实现，支持高效的前缀匹配
   - 应用于网络路由器的路由表查找

架构视角总结:
- Skip List在系统设计中的价值:
  - 实现简单: 相比平衡树，Skip List的实现更加简单
  - 性能稳定: 平均时间复杂度与平衡树相当
  - 并发友好: 并发实现相对简单
  - 范围查询: 支持高效的范围查询

- 在分布式系统中:
  - 可以用于实现分布式索引
  - 支持数据分片和范围查询

- 在实时系统中:
  - 插入和删除操作不会导致全局重平衡
  - 适合处理实时数据流

- 注意事项:
  - 随机层数生成: 跳表的性能依赖于随机层数生成的质量
  - 空间开销: 需要权衡空间开销和查询性能
  - 最大层数: 需要根据元素数量设置合适的最大层数

面试问法:
1. 解释Skip List的基本原理和实现方式
2. Skip List的时间复杂度和空间复杂度分析
3. Skip List与平衡树的区别和适用场景
4. Skip List的随机层数生成算法
5. Skip List在实际系统中的应用场景
6. 如何实现Skip List的并发版本
7. Skip List的优缺点
8. 如何优化Skip List的性能

延伸学习建议:
1. 学习LevelDB、RocksDB等使用Skip List的数据库实现
2. 了解Redis中有序集合的实现原理
3. 实践项目：实现一个基于Skip List的简单键值存储
4. 研究Skip List的并发实现技术
5. 学习如何在分布式系统中使用Skip List
6. 了解Skip List的变体，如分层Skip List、压缩Skip List等
"""
