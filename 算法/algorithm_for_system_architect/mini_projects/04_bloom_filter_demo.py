"""
文件名: 04_bloom_filter_demo.py
主题: 布隆过滤器演示系统

学习目标:
1. 理解布隆过滤器的工作原理
2. 理解布隆过滤器的误判率计算
3. 理解布隆过滤器在实际应用中的使用场景

核心概念详解:
- 布隆过滤器: 一种概率型数据结构，用于判断一个元素是否在一个集合中，具有空间效率高的特点，但会有一定的误判率
- 哈希函数: 将任意长度的输入映射到固定长度输出的函数
- 位图: 一种使用位来存储数据的数据结构，空间效率高
- 误判率: 布隆过滤器将不存在的元素误判为存在的概率

相关概念:
- 概率型数据结构: 牺牲一定的准确性来换取空间效率的数据结构
- 哈希冲突: 不同的输入产生相同的哈希值的情况
- 负载因子: 位图中已设置的位与总位数的比例
- 空间复杂度: 布隆过滤器使用的存储空间大小

复杂度分析:
- 时间复杂度: 
  - 添加元素: O(k)，其中 k 是哈希函数的数量
  - 查询元素: O(k)
- 空间复杂度: O(m)，其中 m 是位图的大小
- 误判率: 约为 (1 - e^(-kn/m))^k，其中 n 是元素数量

工程意义:
- 在缓存系统中用于快速判断一个键是否存在
- 在分布式系统中用于去重
- 在爬虫系统中用于避免重复爬取
- 在数据库系统中用于减少磁盘IO

架构关联:
- 它如何影响系统性能: 减少了不必要的IO操作，提高了系统响应速度
- 它如何影响扩展性: 可以处理大规模数据集，支持系统横向扩展
- 它如何影响稳定性: 减少了系统的负载，提高了系统的稳定性

注意:
- 这是教学实现，接近工业级实现的核心逻辑
- 与真实工业实现的差异: 工业级实现会使用更高效的哈希函数和位图实现
"""

import math
import mmh3
from bitarray import bitarray

class BloomFilter:
    """布隆过滤器实现"""
    def __init__(self, size, hash_count):
        """
        初始化布隆过滤器
        
        Args:
            size: 位图大小
            hash_count: 哈希函数数量
        """
        self.size = size
        self.hash_count = hash_count
        self.bit_array = bitarray(size)
        self.bit_array.setall(0)
    
    def add(self, item):
        """
        添加元素到布隆过滤器
        
        Args:
            item: 要添加的元素
        """
        for i in range(self.hash_count):
            hash_value = mmh3.hash(item, i) % self.size
            self.bit_array[hash_value] = 1
    
    def contains(self, item):
        """
        判断元素是否在布隆过滤器中
        
        Args:
            item: 要判断的元素
        
        Returns:
            bool: 如果元素可能在集合中返回True，否则返回False
        """
        for i in range(self.hash_count):
            hash_value = mmh3.hash(item, i) % self.size
            if not self.bit_array[hash_value]:
                return False
        return True
    
    def get_false_positive_rate(self, n):
        """
        计算误判率
        
        Args:
            n: 元素数量
        
        Returns:
            float: 误判率
        """
        return (1 - math.exp(-self.hash_count * n / self.size)) ** self.hash_count

# 错误示例：使用固定大小和哈希函数数量的布隆过滤器
class BadBloomFilter:
    """错误的布隆过滤器实现（错误示例）"""
    def __init__(self):
        # 固定大小和哈希函数数量，不适合不同规模的数据集
        self.size = 1000
        self.hash_count = 3
        self.bit_array = bitarray(self.size)
        self.bit_array.setall(0)
    
    def add(self, item):
        for i in range(self.hash_count):
            hash_value = mmh3.hash(item, i) % self.size
            self.bit_array[hash_value] = 1
    
    def contains(self, item):
        for i in range(self.hash_count):
            hash_value = mmh3.hash(item, i) % self.size
            if not self.bit_array[hash_value]:
                return False
        return True

# 工具函数：计算最佳的布隆过滤器参数
def calculate_bloom_filter_params(n, p):
    """
    计算最佳的布隆过滤器参数
    
    Args:
        n: 预计元素数量
        p: 期望的误判率
    
    Returns:
        tuple: (位图大小, 哈希函数数量)
    """
    m = -n * math.log(p) / (math.log(2) ** 2)
    k = (m / n) * math.log(2)
    return int(math.ceil(m)), int(math.ceil(k))

# 示例：URL去重系统
class URLDeduplicator:
    """URL去重系统"""
    def __init__(self, expected_urls, false_positive_rate):
        """
        初始化URL去重系统
        
        Args:
            expected_urls: 预计的URL数量
            false_positive_rate: 期望的误判率
        """
        size, hash_count = calculate_bloom_filter_params(expected_urls, false_positive_rate)
        self.bloom_filter = BloomFilter(size, hash_count)
        self.actual_urls = set()  # 用于验证误判率
    
    def add_url(self, url):
        """
        添加URL到去重系统
        
        Args:
            url: 要添加的URL
        """
        self.bloom_filter.add(url)
        self.actual_urls.add(url)
    
    def is_duplicate(self, url):
        """
        判断URL是否重复
        
        Args:
            url: 要判断的URL
        
        Returns:
            bool: 如果URL可能重复返回True，否则返回False
        """
        return self.bloom_filter.contains(url)
    
    def test_false_positive_rate(self, test_urls):
        """
        测试误判率
        
        Args:
            test_urls: 测试URL列表
        
        Returns:
            float: 实际误判率
        """
        false_positives = 0
        total = 0
        
        for url in test_urls:
            if url not in self.actual_urls:
                total += 1
                if self.bloom_filter.contains(url):
                    false_positives += 1
        
        return false_positives / total if total > 0 else 0

# 示例：缓存键存在性检查
class CacheKeyChecker:
    """缓存键存在性检查"""
    def __init__(self, expected_keys, false_positive_rate):
        """
        初始化缓存键检查器
        
        Args:
            expected_keys: 预计的缓存键数量
            false_positive_rate: 期望的误判率
        """
        size, hash_count = calculate_bloom_filter_params(expected_keys, false_positive_rate)
        self.bloom_filter = BloomFilter(size, hash_count)
    
    def add_key(self, key):
        """
        添加缓存键
        
        Args:
            key: 缓存键
        """
        self.bloom_filter.add(key)
    
    def might_contain(self, key):
        """
        检查缓存键是否可能存在
        
        Args:
            key: 缓存键
        
        Returns:
            bool: 如果键可能存在返回True，否则返回False
        """
        return self.bloom_filter.contains(key)

# 性能测试函数
def performance_test():
    """性能测试"""
    print("=== 性能测试 ===")
    
    # 测试不同大小的布隆过滤器
    test_sizes = [1000, 10000, 100000]
    for size in test_sizes:
        print(f"\n测试元素数量: {size}")
        
        # 计算最佳参数
        optimal_size, optimal_hash_count = calculate_bloom_filter_params(size, 0.01)
        print(f"最佳位图大小: {optimal_size}, 最佳哈希函数数量: {optimal_hash_count}")
        
        # 创建布隆过滤器
        bloom_filter = BloomFilter(optimal_size, optimal_hash_count)
        
        # 添加元素
        import time
        start_time = time.time()
        for i in range(size):
            bloom_filter.add(f"element_{i}")
        add_time = time.time() - start_time
        print(f"添加 {size} 个元素耗时: {add_time:.4f} 秒")
        
        # 测试查询
        start_time = time.time()
        for i in range(size):
            bloom_filter.contains(f"element_{i}")
        query_time = time.time() - start_time
        print(f"查询 {size} 个元素耗时: {query_time:.4f} 秒")
        
        # 测试误判率
        false_positives = 0
        for i in range(size, size + 10000):
            if bloom_filter.contains(f"element_{i}"):
                false_positives += 1
        false_positive_rate = false_positives / 10000
        print(f"实际误判率: {false_positive_rate:.4f}")
    
    print("=== 性能测试完成 ===")

# 主函数
if __name__ == "__main__":
    print("=== 布隆过滤器演示系统 ===")
    
    # 示例1：基本使用
    print("\n示例1：基本使用")
    bloom_filter = BloomFilter(1000, 3)
    
    # 添加元素
    bloom_filter.add("apple")
    bloom_filter.add("banana")
    bloom_filter.add("orange")
    
    # 测试存在的元素
    print(f"apple 在集合中: {bloom_filter.contains('apple')}")
    print(f"banana 在集合中: {bloom_filter.contains('banana')}")
    print(f"orange 在集合中: {bloom_filter.contains('orange')}")
    
    # 测试不存在的元素
    print(f"grape 在集合中: {bloom_filter.contains('grape')}")
    print(f"pear 在集合中: {bloom_filter.contains('pear')}")
    
    # 示例2：URL去重
    print("\n示例2：URL去重")
    deduplicator = URLDeduplicator(10000, 0.01)
    
    # 添加一些URL
    for i in range(10000):
        deduplicator.add_url(f"http://example.com/page_{i}")
    
    # 测试重复URL
    print(f"http://example.com/page_5000 是重复的: {deduplicator.is_duplicate('http://example.com/page_5000')}")
    
    # 测试新URL
    print(f"http://example.com/page_10000 是重复的: {deduplicator.is_duplicate('http://example.com/page_10000')}")
    
    # 测试误判率
    test_urls = [f"http://example.com/test_{i}" for i in range(10000)]
    false_positive_rate = deduplicator.test_false_positive_rate(test_urls)
    print(f"URL去重系统的实际误判率: {false_positive_rate:.4f}")
    
    # 示例3：缓存键检查
    print("\n示例3：缓存键检查")
    cache_checker = CacheKeyChecker(100000, 0.001)
    
    # 添加一些缓存键
    for i in range(100000):
        cache_checker.add_key(f"user:{i}")
    
    # 测试缓存键
    print(f"user:50000 可能在缓存中: {cache_checker.might_contain('user:50000')}")
    print(f"user:150000 可能在缓存中: {cache_checker.might_contain('user:150000')}")
    
    # 运行性能测试
    performance_test()

# 架构视角总结:
"""
布隆过滤器是一种高效的概率型数据结构，在系统架构中具有重要的应用价值：

1. 空间效率: 布隆过滤器使用位图存储数据，空间效率非常高，适合处理大规模数据集
2. 查询效率: 查询操作的时间复杂度是O(k)，其中k是哈希函数的数量，与数据规模无关
3. 误判可控: 通过调整位图大小和哈希函数数量，可以控制误判率在可接受的范围内
4. 无假阴性: 布隆过滤器不会将存在的元素误判为不存在，这在很多场景下是关键要求

在实际系统中，布隆过滤器的应用场景包括：
- 缓存穿透防护: 快速判断一个键是否可能存在于缓存中，避免对后端存储的无效查询
- 分布式系统去重: 在分布式环境中快速去重，减少网络传输和存储开销
- 爬虫URL去重: 避免重复爬取相同的URL，提高爬虫效率
- 数据库查询优化: 减少不必要的磁盘IO操作，提高查询性能

架构师需要理解布隆过滤器的工作原理和适用场景，以便在系统设计中合理使用它来提高系统性能和可靠性。
"""

# 面试问法:
"""
1. 什么是布隆过滤器？它的工作原理是什么？
2. 布隆过滤器的误判率如何计算？如何减少误判率？
3. 布隆过滤器在缓存系统中的应用是什么？
4. 布隆过滤器与哈希表相比有什么优势和劣势？
5. 如何选择布隆过滤器的位图大小和哈希函数数量？
6. 布隆过滤器在分布式系统中的应用场景有哪些？
"""

# 延伸学习建议:
"""
1. 学习布隆过滤器的变体，如计数布隆过滤器和布谷鸟过滤器
2. 研究Redis中的布隆过滤器实现
3. 了解布隆过滤器在大规模系统中的应用案例
4. 实现一个基于布隆过滤器的缓存穿透防护系统
5. 学习其他概率型数据结构，如HyperLogLog和Count-Min Sketch
"""
