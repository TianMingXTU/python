"""
文件名: 03_count_min_sketch_intro.py
主题: Count-Min Sketch 简介

学习目标:
1. 理解Count-Min Sketch的工作原理
2. 掌握Count-Min Sketch的使用方法
3. 理解Count-Min Sketch在系统设计中的应用

核心概念详解:
- Count-Min Sketch：一种用于频率估计的概率型数据结构
- 频率估计：估计元素在数据流中出现的次数
- 哈希函数：将输入映射到哈希值的函数，Count-Min Sketch使用多个哈希函数
- 二维数组：Count-Min Sketch的底层存储结构，用于存储频率计数

相关概念:
- 数据流：连续的、可能无限的元素序列
- 空间效率：使用较少的存储空间来存储数据
- 近似算法：在牺牲一定精度的情况下提高效率的算法
- 哈希碰撞：不同的输入产生相同的哈希值

复杂度分析:
- 时间复杂度：插入和查询操作均为O(k)，其中k是哈希函数的数量
- 空间复杂度：O(k * w)，其中w是数组的宽度
- 估计误差：与哈希函数的数量和数组的宽度有关

工程意义:
- 在网络流量分析中用于统计数据包的频率
- 在用户行为分析中用于统计用户操作的频率
- 在数据库系统中用于优化查询
- 在实时监控系统中用于统计事件的频率

架构关联:
- 它如何影响系统性能：减少存储空间，提高查询速度
- 它如何影响系统扩展性：可以处理大规模数据流
- 它如何影响系统稳定性：减少内存使用，降低系统负载

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异：工业级实现可能会使用更高效的哈希函数和数据结构
"""

import hashlib

class CountMinSketch:
    """
    Count-Min Sketch实现
    
    特性:
    - 支持添加元素并计数
    - 支持估计元素的频率
    - 支持合并多个Count-Min Sketch实例
    """
    
    def __init__(self, width, depth):
        """
        初始化Count-Min Sketch
        
        参数:
        - width: 数组的宽度
        - depth: 数组的深度（哈希函数的数量）
        """
        self.width = width
        self.depth = depth
        # 初始化二维数组，所有元素初始化为0
        self.table = [[0] * width for _ in range(depth)]
    
    def _hash(self, item, i):
        """
        计算元素的哈希值
        
        参数:
        - item: 要哈希的元素
        - i: 哈希函数的索引
        
        返回:
        - 哈希值
        """
        # 使用MD5哈希函数，结合索引生成不同的哈希值
        hash_obj = hashlib.md5(f"{i}:{item}".encode())
        return int(hash_obj.hexdigest(), 16) % self.width
    
    def add(self, item, count=1):
        """
        添加元素到Count-Min Sketch
        
        参数:
        - item: 要添加的元素
        - count: 添加的数量，默认为1
        """
        for i in range(self.depth):
            index = self._hash(item, i)
            self.table[i][index] += count
    
    def estimate(self, item):
        """
        估计元素的频率
        
        参数:
        - item: 要估计的元素
        
        返回:
        - int: 估计的频率
        """
        min_count = float('infinity')
        for i in range(self.depth):
            index = self._hash(item, i)
            min_count = min(min_count, self.table[i][index])
        return min_count
    
    def merge(self, other):
        """
        合并另一个Count-Min Sketch实例
        
        参数:
        - other: 要合并的Count-Min Sketch实例
        
        返回:
        - CountMinSketch: 合并后的Count-Min Sketch实例
        """
        if self.width != other.width or self.depth != other.depth:
            raise ValueError("Count-Min Sketch实例的宽度和深度必须相同")
        
        merged = CountMinSketch(self.width, self.depth)
        for i in range(self.depth):
            for j in range(self.width):
                merged.table[i][j] = self.table[i][j] + other.table[i][j]
        
        return merged


# 错误示例
def buggy_frequency_estimation(items):
    """
    有问题的频率估计实现
    
    问题:
    1. 使用字典存储所有元素的频率，当数据量很大时会占用大量内存
    2. 时间复杂度高，不适合大规模数据流
    """
    # 错误：使用字典存储所有元素的频率，内存使用与元素数量成正比
    frequency = {}
    for item in items:
        if item in frequency:
            frequency[item] += 1
        else:
            frequency[item] = 1
    return frequency


# 示例运行
if __name__ == "__main__":
    print("=== Count-Min Sketch 示例 ===")
    
    # 创建Count-Min Sketch实例
    cms = CountMinSketch(width=1000, depth=5)
    
    # 添加元素
    print("添加元素...")
    items = ["apple", "banana", "apple", "orange", "banana", "apple", "apple", "orange", "banana", "apple"]
    for item in items:
        cms.add(item)
    
    # 估计频率
    print("\n估计频率:")
    for item in set(items):
        estimated = cms.estimate(item)
        actual = items.count(item)
        print(f"{item}: 估计频率={estimated}, 实际频率={actual}")
    
    # 测试合并
    print("\n测试合并操作:")
    cms1 = CountMinSketch(width=1000, depth=5)
    cms2 = CountMinSketch(width=1000, depth=5)
    
    # 向cms1添加元素
    items1 = ["apple", "banana", "apple", "orange"]
    for item in items1:
        cms1.add(item)
    
    # 向cms2添加元素
    items2 = ["banana", "apple", "apple", "orange", "banana", "apple"]
    for item in items2:
        cms2.add(item)
    
    # 合并
    merged_cms = cms1.merge(cms2)
    
    # 估计合并后的频率
    print("\n合并后估计频率:")
    all_items = items1 + items2
    for item in set(all_items):
        estimated = merged_cms.estimate(item)
        actual = all_items.count(item)
        print(f"{item}: 估计频率={estimated}, 实际频率={actual}")
    
    # 示例：网络流量分析
    print("\n=== 网络流量分析示例 ===")
    # 模拟IP地址流量
    import random
    ip流量 = []
    for i in range(10000):
        ip = f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}"
        # 让某些IP出现更频繁
        if i % 10 == 0:
            ip = "192.168.1.1"  # 频繁出现的IP
        ip流量.append(ip)
    
    # 使用Count-Min Sketch估计IP流量
    ip_cms = CountMinSketch(width=1000, depth=5)
    for ip in ip流量:
        ip_cms.add(ip)
    
    # 估计频繁出现的IP的流量
    frequent_ip = "192.168.1.1"
    estimated_count = ip_cms.estimate(frequent_ip)
    actual_count = ip流量.count(frequent_ip)
    
    print(f"IP {frequent_ip} 的估计流量: {estimated_count}")
    print(f"IP {frequent_ip} 的实际流量: {actual_count}")
    print(f"估计误差: {abs(estimated_count - actual_count)}")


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
        import random
        items = []
        for i in range(size):
            # 生成随机字符串
            item = f"item_{random.randint(0, 10000)}"
            items.append(item)
        
        # 测试Count-Min Sketch
        start_time = time.time()
        cms = CountMinSketch(width=1000, depth=5)
        for item in items:
            cms.add(item)
        add_time = time.time() - start_time
        
        # 测试频率估计
        start_time = time.time()
        unique_items = set(items)
        estimates = {item: cms.estimate(item) for item in unique_items}
        estimate_time = time.time() - start_time
        
        # 测试精确计数
        start_time = time.time()
        frequency = {}
        for item in items:
            if item in frequency:
                frequency[item] += 1
            else:
                frequency[item] = 1
        exact_time = time.time() - start_time
        
        # 计算内存使用
        cms_memory = sys.getsizeof(cms.table) / 1024  # KB
        frequency_memory = sys.getsizeof(frequency) / 1024  # KB
        
        # 计算估计误差
        total_error = 0
        for item in unique_items:
            total_error += abs(estimates[item] - frequency[item])
        average_error = total_error / len(unique_items)
        
        print(f"Count-Min Sketch 添加时间: {add_time:.4f} 秒")
        print(f"Count-Min Sketch 估计时间: {estimate_time:.4f} 秒")
        print(f"Count-Min Sketch 内存使用: {cms_memory:.2f} KB")
        print(f"精确计数时间: {exact_time:.4f} 秒")
        print(f"精确计数内存使用: {frequency_memory:.2f} KB")
        print(f"平均估计误差: {average_error:.2f}")


# 架构视角总结
"""
Count-Min Sketch在系统架构中的应用：

1. 网络流量分析：
   - 统计IP地址的访问频率
   - 检测异常流量
   - 分析网络流量模式

2. 用户行为分析：
   - 统计用户操作的频率
   - 识别高频操作
   - 分析用户行为模式

3. 数据库系统：
   - 优化查询，统计查询频率
   - 缓存高频查询结果
   - 分析查询模式

4. 实时监控系统：
   - 统计事件的频率
   - 检测异常事件
   - 分析系统运行状态

5. 推荐系统：
   - 统计物品的被访问频率
   - 基于频率进行推荐
   - 分析用户偏好

设计考虑因素：
- 数组宽度：宽度越大，估计精度越高，但内存使用也越多
- 数组深度：深度越大，估计精度越高，但时间复杂度也越高
- 哈希函数选择：选择具有良好分布性的哈希函数
- 误差控制：根据应用场景选择合适的宽度和深度
- 内存使用：在内存受限的环境中需要权衡精度和内存使用
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是Count-Min Sketch？它的工作原理是什么？
2. Count-Min Sketch的优缺点是什么？
3. Count-Min Sketch的空间复杂度是多少？
4. Count-Min Sketch的估计误差如何计算？
5. Count-Min Sketch在系统设计中的应用场景有哪些？
6. 如何选择Count-Min Sketch的宽度和深度？
7. Count-Min Sketch如何处理大规模数据流？
8. Count-Min Sketch和Bloom Filter的区别是什么？
9. 如何合并多个Count-Min Sketch实例？
10. Count-Min Sketch在实时监控系统中的应用是什么？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习Count-Sketch算法，它是Count-Min Sketch的改进版本
2. 了解Count-Mean-Min Sketch算法，它可以提供更准确的估计
3. 研究Count-Min Sketch在Spark、Flink等流处理系统中的应用
4. 学习如何在分布式系统中使用Count-Min Sketch
5. 了解Count-Min Sketch在Redis、PostgreSQL等数据库中的实现
6. 研究Count-Min Sketch的变种，如Count-Min Sketch with Conservative Updates
7. 学习如何优化Count-Min Sketch的性能和精度
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
