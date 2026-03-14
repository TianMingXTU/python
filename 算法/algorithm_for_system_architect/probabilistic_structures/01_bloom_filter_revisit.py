"""
文件名: 01_bloom_filter_revisit.py
主题: Bloom Filter 回顾

学习目标:
1. 深入理解Bloom Filter的工作原理
2. 掌握Bloom Filter的优化方法
3. 理解Bloom Filter在系统设计中的应用

核心概念详解:
- Bloom Filter：一种空间效率高的概率型数据结构，用于判断一个元素是否在一个集合中
- 误判率：Bloom Filter可能会将不在集合中的元素误判为在集合中，但不会将在集合中的元素误判为不在集合中
- 哈希函数：将输入映射到哈希值的函数，Bloom Filter使用多个哈希函数
- 位数组：Bloom Filter的底层存储结构，用于标记元素是否存在

相关概念:
- 假阳性：将不在集合中的元素误判为在集合中
- 假阴性：将在集合中的元素误判为不在集合中（Bloom Filter不会出现这种情况）
- 负载因子：位数组中已置为1的位的比例
- 最优哈希函数数量：使误判率最小的哈希函数数量

复杂度分析:
- 时间复杂度：插入和查询操作均为O(k)，其中k是哈希函数的数量
- 空间复杂度：O(m)，其中m是位数组的大小
- 误判率：(1 - e^(-kn/m))^k，其中n是集合中的元素数量

工程意义:
- 在缓存系统中用于快速判断元素是否可能存在
- 在网络爬虫中用于避免重复爬取URL
- 在数据库系统中用于优化查询
- 在分布式系统中用于数据去重

架构关联:
- 它如何影响系统性能：减少不必要的IO操作，提高系统响应速度
- 它如何影响系统扩展性：可以处理大规模数据集合
- 它如何影响系统稳定性：减少系统负载，提高系统可靠性

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异：工业级实现可能会使用更高效的哈希函数和位数组实现
"""

import math
import hashlib

class BloomFilter:
    """
    Bloom Filter实现
    
    特性:
    - 支持添加元素
    - 支持查询元素是否可能存在
    - 支持计算误判率
    - 支持优化哈希函数数量
    """
    
    def __init__(self, size, hash_count):
        """
        初始化Bloom Filter
        
        参数:
        - size: 位数组的大小
        - hash_count: 哈希函数的数量
        """
        self.size = size
        self.hash_count = hash_count
        self.bit_array = [0] * size
    
    def _hash(self, item, seed):
        """
        计算元素的哈希值
        
        参数:
        - item: 要哈希的元素
        - seed: 哈希种子，用于生成不同的哈希函数
        
        返回:
        - 哈希值
        """
        # 使用MD5哈希函数，结合种子生成不同的哈希值
        hash_obj = hashlib.md5(f"{seed}:{item}".encode())
        return int(hash_obj.hexdigest(), 16) % self.size
    
    def add(self, item):
        """
        添加元素到Bloom Filter
        
        参数:
        - item: 要添加的元素
        """
        for i in range(self.hash_count):
            index = self._hash(item, i)
            self.bit_array[index] = 1
    
    def contains(self, item):
        """
        查询元素是否可能存在于Bloom Filter中
        
        参数:
        - item: 要查询的元素
        
        返回:
        - bool: 如果元素可能存在，返回True；如果元素一定不存在，返回False
        """
        for i in range(self.hash_count):
            index = self._hash(item, i)
            if self.bit_array[index] == 0:
                return False
        return True
    
    def false_positive_probability(self, n):
        """
        计算误判率
        
        参数:
        - n: 集合中的元素数量
        
        返回:
        - float: 误判率
        """
        # 公式：(1 - e^(-kn/m))^k
        return (1 - math.exp(-self.hash_count * n / self.size)) ** self.hash_count
    
    @staticmethod
    def optimal_hash_count(size, n):
        """
        计算最优哈希函数数量
        
        参数:
        - size: 位数组的大小
        - n: 集合中的元素数量
        
        返回:
        - int: 最优哈希函数数量
        """
        # 公式：(m/n) * ln(2)
        return int((size / n) * math.log(2))
    
    @staticmethod
    def optimal_size(n, p):
        """
        计算最优位数组大小
        
        参数:
        - n: 集合中的元素数量
        - p: 期望的误判率
        
        返回:
        - int: 最优位数组大小
        """
        # 公式：-n * ln(p) / (ln(2))^2
        return int(-n * math.log(p) / (math.log(2) ** 2))


# 错误示例
class BuggyBloomFilter:
    """
    有问题的Bloom Filter实现
    
    问题:
    1. 哈希函数数量固定，没有根据位数组大小和元素数量进行优化
    2. 哈希函数实现简单，可能导致哈希碰撞
    3. 没有考虑误判率的计算
    """
    
    def __init__(self, size):
        self.size = size
        self.bit_array = [0] * size
    
    def _hash(self, item):
        # 错误：使用简单的哈希函数，容易产生碰撞
        return hash(item) % self.size
    
    def add(self, item):
        # 错误：只使用一个哈希函数，误判率高
        index = self._hash(item)
        self.bit_array[index] = 1
    
    def contains(self, item):
        index = self._hash(item)
        return self.bit_array[index] == 1


# 示例运行
if __name__ == "__main__":
    print("=== Bloom Filter 示例 ===")
    
    # 计算最优参数
    n = 1000  # 预计元素数量
    p = 0.01  # 期望误判率
    
    optimal_size = BloomFilter.optimal_size(n, p)
    optimal_hash_count = BloomFilter.optimal_hash_count(optimal_size, n)
    
    print(f"预计元素数量: {n}")
    print(f"期望误判率: {p}")
    print(f"最优位数组大小: {optimal_size}")
    print(f"最优哈希函数数量: {optimal_hash_count}")
    
    # 创建Bloom Filter
    bf = BloomFilter(optimal_size, optimal_hash_count)
    
    # 添加元素
    print("\n添加元素...")
    for i in range(n):
        bf.add(f"item_{i}")
    
    # 测试存在的元素
    print("\n测试存在的元素:")
    for i in range(10):
        item = f"item_{i}"
        print(f"{item} 是否存在: {bf.contains(item)}")
    
    # 测试不存在的元素
    print("\n测试不存在的元素:")
    false_positives = 0
    test_count = 1000
    for i in range(n, n + test_count):
        item = f"item_{i}"
        if bf.contains(item):
            false_positives += 1
    
    actual_fp_rate = false_positives / test_count
    expected_fp_rate = bf.false_positive_probability(n)
    
    print(f"测试 {test_count} 个不存在的元素")
    print(f"实际误判数: {false_positives}")
    print(f"实际误判率: {actual_fp_rate:.4f}")
    print(f"预期误判率: {expected_fp_rate:.4f}")
    
    # 示例：缓存系统中的应用
    print("\n=== 缓存系统中的应用示例 ===")
    # 模拟缓存
    cache = {}
    # 模拟数据库
    database = {f"key_{i}": f"value_{i}" for i in range(1000)}
    
    # 创建Bloom Filter用于缓存键的存在性检查
    cache_bf = BloomFilter(optimal_size, optimal_hash_count)
    # 将数据库中的键添加到Bloom Filter
    for key in database:
        cache_bf.add(key)
    
    # 模拟查询
    def get_value(key):
        # 先检查Bloom Filter
        if not cache_bf.contains(key):
            print(f"{key} 不在数据库中，直接返回None")
            return None
        
        # 检查缓存
        if key in cache:
            print(f"{key} 在缓存中，直接返回")
            return cache[key]
        
        # 检查数据库
        if key in database:
            print(f"{key} 在数据库中，加载到缓存")
            value = database[key]
            cache[key] = value
            return value
        else:
            print(f"{key} 不在数据库中（误判）")
            return None
    
    # 测试存在的键
    print("\n测试存在的键:")
    get_value("key_100")
    get_value("key_100")  # 第二次应该从缓存中获取
    
    # 测试不存在的键
    print("\n测试不存在的键:")
    get_value("key_2000")


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    
    # 测试不同大小的Bloom Filter
    sizes = [1000, 10000, 100000]
    n = 10000
    
    for size in sizes:
        print(f"\n测试大小为 {size} 的Bloom Filter:")
        
        # 计算最优哈希函数数量
        hash_count = BloomFilter.optimal_hash_count(size, n)
        print(f"哈希函数数量: {hash_count}")
        
        bf = BloomFilter(size, hash_count)
        
        # 测试添加操作
        start_time = time.time()
        for i in range(n):
            bf.add(f"item_{i}")
        add_time = time.time() - start_time
        print(f"添加 {n} 个元素耗时: {add_time:.4f} 秒")
        
        # 测试查询操作
        start_time = time.time()
        for i in range(n):
            bf.contains(f"item_{i}")
        query_time = time.time() - start_time
        print(f"查询 {n} 个元素耗时: {query_time:.4f} 秒")
        
        # 测试误判率
        false_positives = 0
        test_count = 10000
        for i in range(n, n + test_count):
            if bf.contains(f"item_{i}"):
                false_positives += 1
        fp_rate = false_positives / test_count
        print(f"误判率: {fp_rate:.4f}")


# 架构视角总结
"""
Bloom Filter在系统架构中的应用：

1. 缓存系统：
   - 快速判断键是否存在于缓存中，减少缓存穿透
   - 提高缓存系统的响应速度和可靠性

2. 网络爬虫：
   - 避免重复爬取URL，提高爬虫效率
   - 减少网络请求，降低服务器负载

3. 数据库系统：
   - 优化查询，减少不必要的数据库访问
   - 提高数据库查询性能

4. 分布式系统：
   - 用于数据去重，减少数据传输
   - 提高分布式系统的效率和可靠性

5. 垃圾邮件过滤：
   - 快速判断邮件是否为垃圾邮件
   - 减少误判率，提高过滤效果

设计考虑因素：
- 位数组大小：根据预期元素数量和期望误判率确定
- 哈希函数数量：根据位数组大小和预期元素数量确定
- 哈希函数选择：选择具有良好分布性的哈希函数
- 内存使用：在内存受限的环境中需要权衡误判率和内存使用
- 动态调整：在元素数量变化较大的场景中，可能需要动态调整Bloom Filter的大小
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是Bloom Filter？它的工作原理是什么？
2. Bloom Filter的优缺点是什么？
3. 如何计算Bloom Filter的最优参数？
4. Bloom Filter的误判率如何计算？
5. Bloom Filter在系统设计中的应用场景有哪些？
6. 如何处理Bloom Filter的误判问题？
7. Bloom Filter和哈希表的区别是什么？
8. 如何实现一个可扩展的Bloom Filter？
9. Bloom Filter在分布式系统中的应用是什么？
10. 如何选择Bloom Filter的哈希函数？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习Counting Bloom Filter，它支持删除操作
2. 了解Scalable Bloom Filter，它支持动态扩展
3. 研究Bloom Filter在大数据处理中的应用
4. 学习如何在分布式系统中使用Bloom Filter
5. 了解Bloom Filter在网络安全中的应用
6. 研究Bloom Filter的变种，如Cuckoo Filter
7. 学习如何优化Bloom Filter的性能和空间效率
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
