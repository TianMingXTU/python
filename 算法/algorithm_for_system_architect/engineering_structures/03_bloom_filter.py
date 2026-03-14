"""
文件名: 03_bloom_filter.py
主题: Bloom Filter（布隆过滤器）

学习目标:
1. 理解Bloom Filter的基本原理和实现
2. 掌握Bloom Filter的核心操作和时间复杂度
3. 理解Bloom Filter在系统设计中的应用

核心概念详解:
- Bloom Filter: 一种空间效率很高的概率型数据结构，用于判断一个元素是否在一个集合中
- 位数组: 用于存储元素的存在信息，初始化为全0
- 哈希函数: 将元素映射到位数组的不同位置
- 误判率: Bloom Filter可能会将不在集合中的元素误判为存在，但不会将在集合中的元素误判为不存在

相关概念:
- 集合成员检测: 判断一个元素是否在集合中
- 空间效率: Bloom Filter使用位数组，空间效率很高
- 时间效率: 插入和查询操作的时间复杂度均为 O(k)，k是哈希函数的数量
- 误判率: 可以通过调整位数组大小和哈希函数数量来控制

复杂度分析:
- 时间复杂度: 插入和查询操作均为 O(k)，k是哈希函数的数量
- 空间复杂度: O(m)，m是位数组的大小
- 误判率: 取决于位数组大小m、元素数量n和哈希函数数量k，误判率公式为 (1 - e^(-kn/m))^k

工程意义:
- 在缓存系统中应用：快速判断一个键是否存在于缓存中，减少缓存穿透
- 在数据库系统中应用：快速判断一个记录是否存在，减少磁盘IO
- 在网络爬虫中应用：快速判断一个URL是否已经被爬取过
- 在分布式系统中应用：快速判断一个元素是否在分布式集合中

架构关联:
- 影响系统的响应时间和空间使用
- 在分布式系统中，Bloom Filter可以减少网络传输和计算开销
- 在大规模系统中，Bloom Filter是一种重要的空间优化技术

注意:
- 这是教学实现，工业级实现可能会有更多优化
- Bloom Filter无法删除元素，这是其设计的局限性
"""

import hashlib
import math


class BloomFilter:
    """
    Bloom Filter的实现
    使用多个哈希函数将元素映射到位数组中
    """
    def __init__(self, size, hash_count):
        """
        初始化Bloom Filter
        :param size: 位数组的大小
        :param hash_count: 哈希函数的数量
        """
        self.size = size
        self.hash_count = hash_count
        # 初始化位数组，使用列表来模拟
        self.bit_array = [0] * size
    
    def _hash(self, item, seed):
        """
        生成哈希值
        :param item: 要哈希的元素
        :param seed: 哈希种子，用于生成不同的哈希函数
        :return: 哈希值
        """
        # 使用MD5哈希，结合种子生成不同的哈希函数
        hash_obj = hashlib.md5(f"{seed}:{item}".encode())
        return int(hash_obj.hexdigest(), 16) % self.size
    
    def add(self, item):
        """
        添加元素到Bloom Filter
        :param item: 要添加的元素
        """
        for i in range(self.hash_count):
            index = self._hash(item, i)
            self.bit_array[index] = 1
    
    def contains(self, item):
        """
        判断元素是否在Bloom Filter中
        :param item: 要判断的元素
        :return: True表示可能存在，False表示一定不存在
        """
        for i in range(self.hash_count):
            index = self._hash(item, i)
            if self.bit_array[index] == 0:
                return False
        return True
    
    def estimated_false_positive_rate(self, n):
        """
        估计误判率
        :param n: 已添加的元素数量
        :return: 估计的误判率
        """
        # 误判率公式: (1 - e^(-kn/m))^k
        k = self.hash_count
        m = self.size
        return (1 - math.exp(-k * n / m)) ** k


def optimal_parameters(n, p):
    """
    计算Bloom Filter的最优参数
    :param n: 预计元素数量
    :param p: 期望的误判率
    :return: (位数组大小, 哈希函数数量)
    """
    # 计算最优位数组大小 m = -n * ln(p) / (ln(2))^2
    m = -n * math.log(p) / (math.log(2) ** 2)
    m = int(m)
    
    # 计算最优哈希函数数量 k = (m/n) * ln(2)
    k = (m / n) * math.log(2)
    k = int(k)
    k = max(1, k)  # 确保至少有一个哈希函数
    
    return m, k


# 错误示例与常见误区
def incorrect_bloom_filter_usage():
    """
    错误示例：Bloom Filter的错误使用
    问题：没有根据元素数量和期望误判率设置合适的参数
    """
    # 错误用法：使用固定大小和哈希函数数量
    wrong_bf = BloomFilter(100, 2)
    
    # 添加大量元素
    for i in range(1000):
        wrong_bf.add(f"item{i}")
    
    # 测试误判率
    false_positives = 0
    test_items = 1000
    for i in range(1000, 2000):
        if wrong_bf.contains(f"item{i}"):
            false_positives += 1
    
    print(f"错误参数的误判率: {false_positives / test_items:.4f}")
    
    # 正确用法：根据元素数量和期望误判率计算参数
    n = 1000
    p = 0.01
    m, k = optimal_parameters(n, p)
    correct_bf = BloomFilter(m, k)
    
    # 添加同样数量的元素
    for i in range(1000):
        correct_bf.add(f"item{i}")
    
    # 测试误判率
    false_positives = 0
    for i in range(1000, 2000):
        if correct_bf.contains(f"item{i}"):
            false_positives += 1
    
    print(f"正确参数的误判率: {false_positives / test_items:.4f}")
    print(f"最优参数 - 位数组大小: {m}, 哈希函数数量: {k}")

def bloom_filter_usage_example():
    """
    Bloom Filter的使用示例
    """
    # 预计元素数量
    n = 1000
    # 期望误判率
    p = 0.01
    
    # 计算最优参数
    m, k = optimal_parameters(n, p)
    bf = BloomFilter(m, k)
    
    # 添加元素
    for i in range(n):
        bf.add(f"user{i}")
    
    # 测试存在的元素
    print("测试存在的元素:")
    for i in range(10):
        print(f"user{i} 存在: {bf.contains(f'user{i}')}")
    
    # 测试不存在的元素
    print("\n测试不存在的元素:")
    false_positives = 0
    test_count = 100
    for i in range(n, n + test_count):
        if bf.contains(f"user{i}"):
            false_positives += 1
    print(f"误判数: {false_positives}, 测试数: {test_count}")
    print(f"实际误判率: {false_positives / test_count:.4f}")
    print(f"估计误判率: {bf.estimated_false_positive_rate(n):.4f}")


def main():
    """
    示例运行
    """
    print("=== Bloom Filter使用示例 ===")
    bloom_filter_usage_example()
    
    print("\n=== 参数设置测试 ===")
    incorrect_bloom_filter_usage()


if __name__ == "__main__":
    main()


"""
性能分析:
- 时间复杂度:
  - 插入操作: O(k)，k是哈希函数的数量
  - 查询操作: O(k)，k是哈希函数的数量
  - 优点: 时间复杂度与元素数量无关，只与哈希函数数量有关

- 空间复杂度:
  - O(m)，m是位数组的大小
  - 优点: 空间效率很高，每个元素只需要几个比特位

- 误判率:
  - 取决于位数组大小m、元素数量n和哈希函数数量k
  - 误判率公式: (1 - e^(-kn/m))^k
  - 可以通过调整参数来控制误判率

工程应用场景:
1. 缓存系统:
   - 防止缓存穿透: 快速判断一个键是否存在于缓存中
   - 应用于Redis、Memcached等缓存系统

2. 数据库系统:
   - 快速判断一个记录是否存在，减少磁盘IO
   - 应用于数据库查询优化

3. 网络爬虫:
   - 快速判断一个URL是否已经被爬取过
   - 避免重复爬取，提高爬虫效率

4. 分布式系统:
   - 快速判断一个元素是否在分布式集合中
   - 减少网络传输和计算开销

5. 垃圾邮件过滤:
   - 快速判断一个邮件是否是垃圾邮件
   - 基于已知垃圾邮件的特征构建Bloom Filter

6. 拼写检查:
   - 快速判断一个单词是否在字典中
   - 提高拼写检查的效率

架构视角总结:
- Bloom Filter在系统设计中的价值:
  - 空间效率高: 可以用很少的空间存储大量元素的存在信息
  - 时间效率高: 插入和查询操作的时间复杂度均为 O(k)
  - 误判可控: 可以通过调整参数来控制误判率

- 在分布式系统中:
  - 减少网络传输: 避免不必要的远程查询
  - 提高系统响应速度: 本地快速判断，减少远程调用

- 在大规模系统中:
  - 内存优化: 用位数组代替传统的集合结构，节省内存
  - 性能优化: 减少磁盘IO和网络开销

- 注意事项:
  - 无法删除元素: Bloom Filter的设计不支持删除操作
  - 误判率: 存在一定的误判率，需要根据业务需求设置合适的参数
  - 参数选择: 需要根据预计元素数量和期望误判率计算最优参数

面试问法:
1. 解释Bloom Filter的基本原理和实现方式
2. Bloom Filter的时间复杂度和空间复杂度分析
3. 如何计算Bloom Filter的最优参数
4. Bloom Filter的误判率如何计算和控制
5. Bloom Filter与其他数据结构的区别
6. Bloom Filter在实际系统中的应用场景
7. Bloom Filter的局限性和解决方案
8. 如何处理Bloom Filter的删除操作

延伸学习建议:
1. 学习Counting Bloom Filter，支持删除操作
2. 学习Cuckoo Filter，一种更先进的概率型数据结构
3. 了解Bloom Filter在Redis等缓存系统中的实现
4. 实践项目：实现一个基于Bloom Filter的缓存穿透防护系统
5. 研究Bloom Filter在分布式系统中的应用
6. 学习如何在实际系统中平衡Bloom Filter的空间使用和误判率
"""
