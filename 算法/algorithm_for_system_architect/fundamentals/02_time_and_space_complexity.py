"""
文件名: 02_time_and_space_complexity.py
主题: 时间与空间复杂度分析

学习目标:
1. 理解时间复杂度和空间复杂度的概念
2. 掌握大O表示法的使用
3. 理解不同复杂度级别的性能差异
4. 学会分析算法的复杂度

核心概念详解:
- 时间复杂度：算法执行时间随输入规模增长的变化趋势
- 空间复杂度：算法运行所需的额外空间随输入规模增长的变化趋势
- 大O表示法：用于描述算法复杂度的数学符号

相关概念:
- 最好情况复杂度：算法在最佳输入下的性能
- 平均情况复杂度：算法在所有可能输入下的平均性能
- 最坏情况复杂度：算法在最差输入下的性能
- 常数因子：实际运行时间中的常数系数

复杂度分析:
- 常见时间复杂度：O(1) < O(log n) < O(n) < O(n log n) < O(n²) < O(2ⁿ) < O(n!)
- 空间复杂度分析方法与时间复杂度类似

工程意义:
- 复杂度分析是预测算法性能的重要工具
- 帮助架构师在设计阶段评估系统性能
- 指导算法选择和优化方向

架构关联:
- 系统架构设计中需要考虑算法复杂度对系统性能的影响
- 高并发系统中，算法复杂度直接影响系统的吞吐量和响应时间

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中需要结合具体硬件和环境进行性能测试
"""

# 时间与空间复杂度分析

## 为什么需要复杂度分析？

"""
在系统设计中，复杂度分析具有以下重要意义：

1. **预测性能**：通过复杂度分析，可以预测算法在不同输入规模下的性能表现
2. **比较算法**：提供了一种客观比较不同算法性能的方法
3. **资源规划**：帮助评估系统所需的计算资源
4. **性能瓶颈识别**：快速识别系统中的性能瓶颈
5. **设计决策**：指导架构设计中的算法选择

## 时间复杂度

### 基本概念

时间复杂度是指算法执行时间随输入规模增长的变化趋势。它关注的是当输入规模n趋近于无穷大时，算法执行时间的增长速率。

### 大O表示法

大O表示法是描述算法复杂度的标准方法，它表示算法执行时间的上界。

常见的时间复杂度级别：

| 复杂度 | 名称 | 增长速率 | 示例算法 |
|-------|------|----------|----------|
| O(1) | 常数时间 | 固定 | 数组访问 |
| O(log n) | 对数时间 | 缓慢增长 | 二分查找 |
| O(n) | 线性时间 | 线性增长 | 线性搜索 |
| O(n log n) | 线性对数时间 | 适度增长 | 快速排序、归并排序 |
| O(n²) | 平方时间 | 较快增长 | 冒泡排序、选择排序 |
| O(2ⁿ) | 指数时间 | 极快增长 | 递归斐波那契 |
| O(n!) | 阶乘时间 | 爆炸式增长 | 旅行商问题的暴力解法 |

### 时间复杂度分析方法

1. **找出基本操作**：确定算法中最频繁执行的操作
2. **计算执行次数**：分析基本操作的执行次数与输入规模n的关系
3. **取最高阶项**：忽略低阶项和常数因子
4. **使用大O表示**：用大O符号表示复杂度

### 示例分析

#### 示例1：线性搜索

```python
def linear_search(arr, target):
    for i in range(len(arr)):  # 基本操作：循环n次
        if arr[i] == target:  # 基本操作：最多执行n次
            return i
    return -1
```

时间复杂度：O(n)，因为最坏情况下需要遍历整个数组。

#### 示例2：二分搜索

```python
def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:  # 循环次数：log2(n)
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1
```

时间复杂度：O(log n)，因为每次循环都将搜索范围减半。

#### 示例3：嵌套循环

```python
def nested_loop(n):
    count = 0
    for i in range(n):  # 外层循环：n次
        for j in range(n):  # 内层循环：n次/外层循环
            count += 1
    return count
```

时间复杂度：O(n²)，因为内层循环执行n次，外层循环也执行n次，总执行次数为n×n。

## 空间复杂度

### 基本概念

空间复杂度是指算法运行所需的额外空间随输入规模增长的变化趋势。它关注的是算法除了输入数据外，还需要多少额外的存储空间。

### 空间复杂度分析方法

1. **识别额外空间**：确定算法中使用的额外空间
2. **分析空间使用量**：分析额外空间与输入规模n的关系
3. **使用大O表示**：用大O符号表示空间复杂度

### 示例分析

#### 示例1：常数空间

```python
def constant_space(n):
    a = 1  # 常数空间
    b = 2  # 常数空间
    return a + b
```

空间复杂度：O(1)，因为额外空间与输入规模无关。

#### 示例2：线性空间

```python
def linear_space(n):
    arr = [0] * n  # 线性空间：O(n)
    return arr
```

空间复杂度：O(n)，因为额外空间与输入规模n成正比。

#### 示例3：递归空间

```python
def recursive_function(n):
    if n <= 1:
        return n
    return recursive_function(n-1) + recursive_function(n-2)
```

空间复杂度：O(n)，因为递归调用栈的深度为n。

## 最好、平均、最坏情况复杂度

### 最好情况复杂度

最好情况复杂度是指算法在最佳输入下的性能。例如，线性搜索在第一个元素就找到目标时的时间复杂度为O(1)。

### 平均情况复杂度

平均情况复杂度是指算法在所有可能输入下的平均性能。计算平均情况复杂度需要考虑所有可能的输入及其出现的概率。

### 最坏情况复杂度

最坏情况复杂度是指算法在最差输入下的性能。例如，线性搜索在最后一个元素才找到目标或找不到目标时的时间复杂度为O(n)。

在实际应用中，我们通常关注最坏情况复杂度，因为它给出了算法性能的上界，有助于系统设计中的资源规划。

## 复杂度分析的实际应用

### 工程中的复杂度考量

1. **实时系统**：对时间复杂度要求严格，通常需要O(1)或O(log n)的算法
2. **内存受限系统**：对空间复杂度要求严格，需要优化内存使用
3. **大数据处理**：需要考虑算法在大规模数据下的性能表现
4. **高并发系统**：算法复杂度直接影响系统的吞吐量

### 复杂度与实际性能的关系

需要注意的是，复杂度分析是一种理论分析，实际性能还受到以下因素的影响：

1. **硬件性能**：CPU速度、内存访问速度等
2. **实现细节**：代码优化程度、编译器优化等
3. **数据特性**：输入数据的分布情况
4. **常数因子**：算法中的常数系数

## 常见错误与误区

1. **忽略常数因子**：在实际应用中，常数因子可能对性能产生显著影响
2. **只关注时间复杂度**：忽略空间复杂度可能导致内存不足
3. **过度追求低复杂度**：复杂的算法可能增加维护成本
4. **忽略实际数据特性**：理论复杂度分析可能与实际数据分布不符
5. **错误分析递归算法**：递归算法的时间复杂度分析容易出错

## 架构师视角

作为架构师，你需要：

1. **在设计阶段进行复杂度分析**：预测系统在不同规模下的性能
2. **根据具体场景选择合适的算法**：在时间复杂度和空间复杂度之间做出权衡
3. **考虑系统的可扩展性**：选择能够支持系统规模增长的算法
4. **进行性能测试验证**：通过实际测试验证理论分析的结果
5. **持续优化**：根据系统运行情况不断优化算法和数据结构

## 面试可能的问题

1. 解释时间复杂度和空间复杂度的概念
2. 分析常见算法的时间复杂度
3. 比较不同复杂度级别的性能差异
4. 如何在时间复杂度和空间复杂度之间做出权衡
5. 举例说明在系统设计中如何应用复杂度分析

## 延伸学习建议

1. 学习高级数据结构的复杂度分析
2. 研究并行算法的复杂度分析
3. 学习如何通过性能测试验证复杂度分析结果
4. 参与开源项目，实践复杂度分析
5. 学习分布式系统中的复杂度分析

"""
# 示例运行

# 定义示例中使用的函数
def linear_search(arr, target):
    for i in range(len(arr)):
        if arr[i] == target:
            return i
    return -1

def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1

def nested_loop(n):
    count = 0
    for i in range(n):
        for j in range(n):
            count += 1
    return count

if __name__ == "__main__":
    import time
    import matplotlib.pyplot as plt
    import numpy as np
    
    # 测试不同算法的性能
    def test_linear_search(n):
        arr = list(range(n))
        target = n - 1  # 最坏情况：目标在最后
        start = time.time()
        linear_search(arr, target)
        end = time.time()
        return end - start
    
    def test_binary_search(n):
        arr = list(range(n))
        target = n - 1  # 最坏情况：目标在最后
        start = time.time()
        binary_search(arr, target)
        end = time.time()
        return end - start
    
    def test_nested_loop(n):
        start = time.time()
        nested_loop(n)
        end = time.time()
        return end - start
    
    # 测试不同输入规模
    sizes = [1000, 2000, 4000, 8000, 16000]
    linear_times = []
    binary_times = []
    nested_times = []
    
    for size in sizes:
        linear_times.append(test_linear_search(size))
        binary_times.append(test_binary_search(size))
        # 嵌套循环测试用较小的规模
        if size <= 4000:
            nested_times.append(test_nested_loop(size // 10))
        else:
            nested_times.append(0)
    
    # 绘制性能对比图
    plt.figure(figsize=(10, 6))
    plt.plot(sizes, linear_times, label='线性搜索 O(n)')
    plt.plot(sizes, binary_times, label='二分搜索 O(log n)')
    plt.plot(sizes, nested_times, label='嵌套循环 O(n²)')
    plt.xlabel('输入规模')
    plt.ylabel('运行时间 (秒)')
    plt.title('不同算法的性能对比')
    plt.legend()
    plt.grid(True)
    plt.savefig('complexity_comparison.png')
    print("性能对比图已保存为 complexity_comparison.png")
    
    # 打印具体时间
    print("\n各算法运行时间:")
    print(f"{'输入规模':<10} {'线性搜索':<10} {'二分搜索':<10} {'嵌套循环':<10}")
    for i, size in enumerate(sizes):
        print(f"{size:<10} {linear_times[i]:<10.6f} {binary_times[i]:<10.6f} {nested_times[i]:<10.6f}")