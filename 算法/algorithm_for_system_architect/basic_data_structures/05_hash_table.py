"""
文件名: 05_hash_table.py
主题: 哈希表

学习目标:
1. 理解哈希表的基本概念和特性
2. 掌握哈希函数的设计原则
3. 理解哈希冲突的解决方法
4. 掌握哈希表的基本操作
5. 理解哈希表在系统设计中的应用

核心概念详解:
- 哈希表：一种通过哈希函数将键映射到值的数据结构
- 哈希函数：将键转换为哈希值的函数
- 哈希冲突：不同的键产生相同的哈希值
- 负载因子：哈希表中元素数量与容量的比值
- 桶：哈希表中存储元素的基本单元

相关概念:
- 链地址法：通过链表解决哈希冲突
- 开放寻址法：通过探测找到空位置解决哈希冲突
- 再哈希法：使用多个哈希函数解决冲突
- 扩容：当负载因子超过阈值时，增加哈希表容量
- 缩容：当负载因子过低时，减小哈希表容量

复杂度分析:
- 平均情况：
  - 插入：O(1)
  - 删除：O(1)
  - 查找：O(1)
- 最坏情况：
  - 插入：O(n)
  - 删除：O(n)
  - 查找：O(n)

工程意义:
- 哈希表在需要快速查找、插入和删除的场景中广泛应用
- 哈希表是许多高级数据结构和算法的基础
- 哈希表在缓存、数据库索引、负载均衡等系统组件中起着重要作用

架构关联:
- 哈希表在缓存系统中用于快速查找缓存项
- 哈希表在数据库中用于索引实现
- 架构师需要理解哈希表的工作原理以优化系统性能

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中，Python的dict已经是哈希表的实现
"""

# 哈希表

## 什么是哈希表？

哈希表是一种通过哈希函数将键映射到值的数据结构。它的特点是：

1. **高效查找**：平均情况下，查找、插入和删除操作的时间复杂度为O(1)
2. **键值对存储**：存储键值对，通过键快速查找值
3. **哈希函数**：使用哈希函数将键转换为索引
4. **冲突处理**：需要处理不同键产生相同哈希值的情况

## 哈希函数的设计

一个好的哈希函数应该具有以下特性：

1. **确定性**：相同的键总是产生相同的哈希值
2. **均匀分布**：哈希值应该均匀分布在哈希表的范围内
3. **高效计算**：哈希函数的计算应该快速
4. **雪崩效应**：输入的微小变化应该导致哈希值的显著变化

### 常见的哈希函数

1. **除法哈希法**：h(k) = k mod m，其中m是哈希表的大小
2. **乘法哈希法**：h(k) = floor(m * (k * A mod 1))，其中A是一个常数
3. **斐波那契哈希法**：利用黄金比例进行哈希计算
4. **字符串哈希**：对字符串的每个字符进行加权计算

## 哈希冲突的解决方法

### 1. 链地址法（Separate Chaining）

将具有相同哈希值的元素存储在同一个链表中。

### 2. 开放寻址法（Open Addressing）

当发生冲突时，通过探测找到下一个空位置。

- **线性探测**：h(k, i) = (h(k) + i) mod m
- **二次探测**：h(k, i) = (h(k) + i²) mod m
- **双重哈希**：h(k, i) = (h1(k) + i * h2(k)) mod m

### 3. 再哈希法（Rehashing）

使用多个哈希函数，当一个哈希函数产生冲突时，使用另一个哈希函数。

## 哈希表的实现

### 使用链地址法实现

```python
class HashTable:
    def __init__(self, capacity=16, load_factor=0.75):
        """
        初始化哈希表
        capacity: 初始容量
        load_factor: 负载因子阈值，超过该值时扩容
        """
        self.capacity = capacity
        self.load_factor = load_factor
        self.size = 0
        # 初始化桶数组，每个桶是一个链表
        self.buckets = [[] for _ in range(capacity)]
    
    def _hash(self, key):
        """
        哈希函数
        时间复杂度：O(1)
        """
        # Python内置的hash函数已经很高效
        return hash(key) % self.capacity
    
    def put(self, key, value):
        """
        插入或更新键值对
        时间复杂度：平均O(1)，最坏O(n)
        """
        # 计算哈希值
        index = self._hash(key)
        bucket = self.buckets[index]
        
        # 检查键是否已存在
        for i, (k, v) in enumerate(bucket):
            if k == key:
                # 更新值
                bucket[i] = (key, value)
                return
        
        # 键不存在，添加新键值对
        bucket.append((key, value))
        self.size += 1
        
        # 检查负载因子，超过阈值则扩容
        if self.size / self.capacity > self.load_factor:
            self._resize(self.capacity * 2)
    
    def get(self, key):
        """
        获取键对应的值
        时间复杂度：平均O(1)，最坏O(n)
        """
        index = self._hash(key)
        bucket = self.buckets[index]
        
        for k, v in bucket:
            if k == key:
                return v
        
        return None
    
    def remove(self, key):
        """
        删除键值对
        时间复杂度：平均O(1)，最坏O(n)
        """
        index = self._hash(key)
        bucket = self.buckets[index]
        
        for i, (k, v) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self.size -= 1
                
                # 检查负载因子，过低则缩容
                if self.size > 0 and self.size / self.capacity < self.load_factor / 4:
                    self._resize(self.capacity // 2)
                return True
        
        return False
    
    def _resize(self, new_capacity):
        """
        调整哈希表容量
        时间复杂度：O(n)
        """
        # 创建新的桶数组
        new_buckets = [[] for _ in range(new_capacity)]
        
        # 重新哈希所有键值对
        for bucket in self.buckets:
            for key, value in bucket:
                new_index = hash(key) % new_capacity
                new_buckets[new_index].append((key, value))
        
        # 更新属性
        self.buckets = new_buckets
        self.capacity = new_capacity
    
    def __contains__(self, key):
        """
        检查键是否存在
        时间复杂度：平均O(1)，最坏O(n)
        """
        return self.get(key) is not None
    
    def __len__(self):
        """
        返回哈希表大小
        时间复杂度：O(1)
        """
        return self.size
    
    def __str__(self):
        """
        返回哈希表的字符串表示
        """
        result = []
        for i, bucket in enumerate(self.buckets):
            if bucket:
                result.append(f"Bucket {i}: {bucket}")
        return "\n".join(result)
```

## 哈希表的工程应用

### 应用场景

1. **缓存系统**：如Redis、Memcached等
2. **数据库索引**：如MySQL的哈希索引
3. **负载均衡**：如一致性哈希
4. **去重**：如爬虫的URL去重
5. **计数器**：如统计单词出现次数
6. **关联数组**：如Python的dict、JavaScript的Object

### 实际应用示例

#### 示例1：两数之和

```python
def two_sum(nums, target):
    """
    给定一个整数数组 nums 和一个整数目标值 target，请你在该数组中找出和为目标值 target 的那两个整数，并返回它们的数组下标。
    
    时间复杂度：O(n)
    空间复杂度：O(n)
    """
    hash_map = {}
    for i, num in enumerate(nums):
        complement = target - num
        if complement in hash_map:
            return [hash_map[complement], i]
        hash_map[num] = i
    return []
```

#### 示例2：单词频率统计

```python
def word_frequency(words):
    """
    统计单词出现的频率
    
    时间复杂度：O(n)
    空间复杂度：O(n)
    """
    frequency = {}
    for word in words:
        if word in frequency:
            frequency[word] += 1
        else:
            frequency[word] = 1
    return frequency
```

#### 示例3：缓存实现

```python
class SimpleCache:
    """
    简单的缓存实现
    """
    def __init__(self, capacity=100):
        self.capacity = capacity
        self.cache = {}
        self.order = []  # 记录访问顺序
    
    def get(self, key):
        """
        获取缓存值
        """
        if key in self.cache:
            # 更新访问顺序
            self.order.remove(key)
            self.order.append(key)
            return self.cache[key]
        return None
    
    def put(self, key, value):
        """
        设置缓存值
        """
        if key in self.cache:
            # 更新值和访问顺序
            self.cache[key] = value
            self.order.remove(key)
            self.order.append(key)
        else:
            # 检查容量
            if len(self.cache) >= self.capacity:
                # 删除最早访问的项
                oldest_key = self.order.pop(0)
                del self.cache[oldest_key]
            # 添加新项
            self.cache[key] = value
            self.order.append(key)
```

## 哈希表与其他数据结构的对比

| 数据结构 | 查找时间 | 插入时间 | 删除时间 | 顺序遍历 | 适用场景 |
|---------|---------|---------|---------|---------|----------|
| 哈希表 | O(1) | O(1) | O(1) | 无 | 快速查找、插入、删除 |
| 数组 | O(1) | O(n) | O(n) | O(n) | 随机访问 |
| 链表 | O(n) | O(1) | O(1) | O(n) | 频繁插入删除 |
| 二叉搜索树 | O(log n) | O(log n) | O(log n) | O(n) | 有序数据 |

## 常见错误与误区

1. **哈希函数设计不当**：导致哈希冲突过多，性能下降
2. **负载因子设置不合理**：负载因子过高导致冲突增加，过低导致空间浪费
3. **扩容策略不当**：扩容时重新哈希所有元素，可能导致性能波动
4. **键的哈希值不稳定**：可变对象作为键可能导致哈希值变化，破坏哈希表
5. **内存泄漏**：在某些实现中，删除元素后没有正确释放内存

## 架构师视角

作为架构师，你需要：

1. **选择合适的哈希表实现**：根据具体场景选择链地址法或开放寻址法
2. **设计合理的哈希函数**：确保哈希值均匀分布，减少冲突
3. **设置合适的负载因子**：平衡时间复杂度和空间复杂度
4. **优化扩容策略**：避免扩容时的性能波动
5. **理解哈希表在系统中的应用**：如缓存、索引等
6. **考虑并发安全**：在多线程环境中使用线程安全的哈希表实现

## 面试可能的问题

1. 解释哈希表的工作原理
2. 哈希冲突的解决方法有哪些？
3. 如何设计一个好的哈希函数？
4. 哈希表的时间复杂度分析
5. 哈希表在系统设计中的应用场景
6. 哈希表与其他数据结构的对比

## 延伸学习建议

1. 学习一致性哈希的原理和应用
2. 研究Redis等缓存系统的哈希表实现
3. 学习布隆过滤器等基于哈希的数据结构
4. 了解哈希表在分布式系统中的应用
5. 实践实现各种哈希表的变体

# 示例运行

if __name__ == "__main__":
    # 测试哈希表
    print("测试哈希表:")
    hash_table = HashTable()
    
    # 插入键值对
    hash_table.put("name", "Alice")
    hash_table.put("age", 25)
    hash_table.put("city", "New York")
    print(f"插入后哈希表:\n{hash_table}")
    print(f"哈希表大小: {len(hash_table)}")
    
    # 获取值
    print(f"获取name: {hash_table.get('name')}")
    print(f"获取age: {hash_table.get('age')}")
    print(f"获取不存在的键: {hash_table.get('nonexistent')}")
    
    # 更新值
    hash_table.put("age", 26)
    print(f"更新age后: {hash_table.get('age')}")
    
    # 删除键
    print(f"删除city: {hash_table.remove('city')}")
    print(f"删除后哈希表:\n{hash_table}")
    print(f"哈希表大小: {len(hash_table)}")
    
    # 测试键是否存在
    print(f"name存在: {'name' in hash_table}")
    print(f"city存在: {'city' in hash_table}")
    
    # 测试两数之和
    print("\n测试两数之和:")
    nums = [2, 7, 11, 15]
    target = 9
    result = two_sum(nums, target)
    print(f"输入: {nums}, target={target}")
    print(f"输出: {result}")
    
    # 测试单词频率统计
    print("\n测试单词频率统计:")
    words = ["apple", "banana", "apple", "orange", "banana", "apple"]
    frequency = word_frequency(words)
    print(f"输入: {words}")
    print(f"输出: {frequency}")
    
    # 测试简单缓存
    print("\n测试简单缓存:")
    cache = SimpleCache(capacity=3)
    cache.put("key1", "value1")
    cache.put("key2", "value2")
    cache.put("key3", "value3")
    print(f"缓存内容: {cache.cache}")
    
    # 访问key1，使其成为最近访问
    print(f"获取key1: {cache.get('key1')}")
    # 添加新键，应该删除最早访问的key2
    cache.put("key4", "value4")
    print(f"添加key4后缓存内容: {cache.cache}")
    print(f"获取key2: {cache.get('key2')}")