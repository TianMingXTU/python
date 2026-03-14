"""
文件名: 02_hyperloglog_intro.py
主题: HyperLogLog 简介

学习目标:
1. 理解HyperLogLog的工作原理
2. 掌握HyperLogLog的使用方法
3. 理解HyperLogLog在系统设计中的应用

核心概念详解:
- HyperLogLog：一种用于估计集合基数的概率型数据结构
- 基数：集合中不同元素的数量
- 调和平均数：一种计算平均值的方法，对异常值不敏感
- 伯努利过程：一种随机过程，每次试验只有两种可能的结果

相关概念:
-  cardinality estimation：基数估计
- 哈希函数：将输入映射到哈希值的函数
- 随机化算法：使用随机过程来解决问题的算法
- 空间效率：使用较少的存储空间来存储数据

复杂度分析:
- 时间复杂度：插入操作O(1)，查询操作O(1)
- 空间复杂度：O(log log n)，其中n是集合的基数
- 相对误差：约为1.04/√m，其中m是桶的数量

工程意义:
- 在大数据系统中用于快速估计集合的基数
- 在网络流量分析中用于统计唯一IP地址的数量
- 在用户行为分析中用于统计独立用户数
- 在数据库系统中用于优化COUNT(DISTINCT)查询

架构关联:
- 它如何影响系统性能：减少存储空间，提高查询速度
- 它如何影响系统扩展性：可以处理大规模数据集合
- 它如何影响系统稳定性：减少内存使用，降低系统负载

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异：工业级实现可能会使用更高效的哈希函数和数据结构
"""

import math
import hashlib

class HyperLogLog:
    """
    HyperLogLog实现
    
    特性:
    - 支持添加元素
    - 支持估计集合的基数
    - 支持合并多个HyperLogLog实例
    """
    
    def __init__(self, b=10):
        """
        初始化HyperLogLog
        
        参数:
        - b: 桶的数量的对数，桶的数量为2^b
        """
        self.b = b
        self.m = 1 << b  # 桶的数量
        self.registers = [0] * self.m  # 寄存器数组
        self.alpha = self._compute_alpha()
    
    def _compute_alpha(self):
        """
        计算alpha参数
        
        返回:
        - alpha: alpha参数
        """
        if self.m == 16:
            return 0.673
        elif self.m == 32:
            return 0.697
        elif self.m == 64:
            return 0.709
        else:
            return 0.7213 / (1 + 1.079 / self.m)
    
    def _hash(self, item):
        """
        计算元素的哈希值
        
        参数:
        - item: 要哈希的元素
        
        返回:
        - 哈希值
        """
        hash_obj = hashlib.md5(str(item).encode())
        return int(hash_obj.hexdigest(), 16)
    
    def add(self, item):
        """
        添加元素到HyperLogLog
        
        参数:
        - item: 要添加的元素
        """
        hash_val = self._hash(item)
        # 计算桶的索引
        index = hash_val & ((1 << self.b) - 1)
        # 计算剩余位的前导零个数
        remaining = hash_val >> self.b
        leading_zeros = 0
        while remaining > 0:
            if remaining & 1 == 0:
                leading_zeros += 1
                remaining >>= 1
            else:
                break
        # 更新寄存器
        self.registers[index] = max(self.registers[index], leading_zeros + 1)
    
    def estimate(self):
        """
        估计集合的基数
        
        返回:
        - float: 估计的基数
        """
        # 计算调和平均数
        harmonic_mean = self.m / sum(1.0 / (1 << r) for r in self.registers)
        # 应用alpha修正
        raw_estimate = self.alpha * (self.m ** 2) * harmonic_mean
        
        # 小基数修正
        if raw_estimate <= 5 * self.m:
            # 计算空桶的数量
            empty_buckets = self.registers.count(0)
            if empty_buckets > 0:
                raw_estimate = self.m * math.log(self.m / empty_buckets)
        # 大基数修正
        elif raw_estimate > (1 << 32) / 30:
            raw_estimate = - (1 << 32) * math.log(1 - raw_estimate / (1 << 32))
        
        return raw_estimate
    
    def merge(self, other):
        """
        合并另一个HyperLogLog实例
        
        参数:
        - other: 要合并的HyperLogLog实例
        
        返回:
        - HyperLogLog: 合并后的HyperLogLog实例
        """
        if self.m != other.m:
            raise ValueError("HyperLogLog实例的桶数量必须相同")
        
        merged = HyperLogLog(self.b)
        for i in range(self.m):
            merged.registers[i] = max(self.registers[i], other.registers[i])
        
        return merged


# 错误示例
def buggy_cardinality_estimation(items):
    """
    有问题的基数估计实现
    
    问题:
    1. 使用精确计数，当数据量很大时会占用大量内存
    2. 时间复杂度高，不适合大规模数据
    """
    # 错误：使用集合存储所有元素，内存使用与元素数量成正比
    unique_items = set()
    for item in items:
        unique_items.add(item)
    return len(unique_items)


# 示例运行
if __name__ == "__main__":
    print("=== HyperLogLog 示例 ===")
    
    # 创建HyperLogLog实例
    hll = HyperLogLog(b=10)  # 1024个桶
    
    # 添加元素
    print("添加元素...")
    n = 100000
    for i in range(n):
        hll.add(f"item_{i}")
    
    # 估计基数
    estimated = hll.estimate()
    print(f"\n实际元素数量: {n}")
    print(f"估计元素数量: {estimated:.2f}")
    print(f"相对误差: {abs(estimated - n) / n * 100:.2f}%")
    
    # 测试合并
    print("\n测试合并操作:")
    hll1 = HyperLogLog(b=10)
    hll2 = HyperLogLog(b=10)
    
    # 向hll1添加元素
    for i in range(50000):
        hll1.add(f"item_{i}")
    
    # 向hll2添加元素
    for i in range(50000, 100000):
        hll2.add(f"item_{i}")
    
    # 合并
    merged_hll = hll1.merge(hll2)
    merged_estimate = merged_hll.estimate()
    
    print(f"hll1 估计基数: {hll1.estimate():.2f}")
    print(f"hll2 估计基数: {hll2.estimate():.2f}")
    print(f"合并后估计基数: {merged_estimate:.2f}")
    print(f"合并后相对误差: {abs(merged_estimate - 100000) / 100000 * 100:.2f}%")
    
    # 示例：网络流量分析
    print("\n=== 网络流量分析示例 ===")
    # 模拟IP地址
    import random
    ips = []
    for i in range(100000):
        ip = f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}"
        ips.append(ip)
    
    # 使用HyperLogLog估计唯一IP地址数量
    ip_hll = HyperLogLog(b=10)
    for ip in ips:
        ip_hll.add(ip)
    
    # 精确计数
    unique_ips = set(ips)
    exact_count = len(unique_ips)
    estimated_count = ip_hll.estimate()
    
    print(f"精确唯一IP地址数量: {exact_count}")
    print(f"估计唯一IP地址数量: {estimated_count:.2f}")
    print(f"相对误差: {abs(estimated_count - exact_count) / exact_count * 100:.2f}%")


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    import sys
    
    # 测试不同大小的数据集
    sizes = [100000, 500000, 1000000]
    
    for size in sizes:
        print(f"\n测试大小为 {size} 的数据集:")
        
        # 生成测试数据
        items = [f"item_{i}" for i in range(size)]
        
        # 测试HyperLogLog
        start_time = time.time()
        hll = HyperLogLog(b=10)
        for item in items:
            hll.add(item)
        add_time = time.time() - start_time
        
        start_time = time.time()
        estimate = hll.estimate()
        estimate_time = time.time() - start_time
        
        # 测试精确计数
        start_time = time.time()
        exact_count = len(set(items))
        exact_time = time.time() - start_time
        
        # 计算内存使用
        hll_memory = sys.getsizeof(hll.registers) / 1024  # KB
        set_memory = sys.getsizeof(set(items)) / 1024  # KB
        
        print(f"HyperLogLog 添加时间: {add_time:.4f} 秒")
        print(f"HyperLogLog 估计时间: {estimate_time:.4f} 秒")
        print(f"HyperLogLog 估计值: {estimate:.2f}")
        print(f"HyperLogLog 内存使用: {hll_memory:.2f} KB")
        print(f"精确计数时间: {exact_time:.4f} 秒")
        print(f"精确计数: {exact_count}")
        print(f"精确计数内存使用: {set_memory:.2f} KB")
        print(f"相对误差: {abs(estimate - exact_count) / exact_count * 100:.2f}%")


# 架构视角总结
"""
HyperLogLog在系统架构中的应用：

1. 大数据分析：
   - 快速估计大规模数据集的基数
   - 减少存储空间，提高分析效率

2. 网络流量分析：
   - 统计唯一IP地址的数量
   - 分析网络流量模式

3. 用户行为分析：
   - 统计独立用户数
   - 分析用户访问模式

4. 数据库系统：
   - 优化COUNT(DISTINCT)查询
   - 减少查询时间和系统负载

5. 分布式系统：
   - 合并多个节点的统计结果
   - 支持大规模分布式数据的基数估计

设计考虑因素：
- 桶的数量：桶的数量越多，估计精度越高，但内存使用也越多
- 哈希函数选择：选择具有良好分布性的哈希函数
- 合并操作：支持多个HyperLogLog实例的合并
- 误差控制：根据应用场景选择合适的桶数量和误差范围
- 内存使用：在内存受限的环境中需要权衡精度和内存使用
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是HyperLogLog？它的工作原理是什么？
2. HyperLogLog的优缺点是什么？
3. HyperLogLog的空间复杂度是多少？
4. HyperLogLog的误差如何计算？
5. HyperLogLog在系统设计中的应用场景有哪些？
6. 如何选择HyperLogLog的桶数量？
7. HyperLogLog如何处理大规模数据？
8. HyperLogLog和Bloom Filter的区别是什么？
9. 如何合并多个HyperLogLog实例？
10. HyperLogLog在数据库系统中的应用是什么？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习LogLog算法，它是HyperLogLog的前身
2. 了解SuperLogLog算法，它是HyperLogLog的改进版本
3. 研究HyperLogLog在Spark、Hadoop等大数据系统中的应用
4. 学习如何在分布式系统中使用HyperLogLog
5. 了解HyperLogLog在Redis、PostgreSQL等数据库中的实现
6. 研究HyperLogLog的变种，如HyperLogLog++
7. 学习如何优化HyperLogLog的性能和精度
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
