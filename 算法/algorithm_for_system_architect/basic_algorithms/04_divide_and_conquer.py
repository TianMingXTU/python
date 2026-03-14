"""
文件名: 04_divide_and_conquer.py
主题: 分治算法 (Divide and Conquer)

学习目标:
1. 理解分治算法的基本原理和思想
2. 掌握经典分治算法的实现
3. 理解分治算法在系统设计中的应用

核心概念详解:
- 分治算法: 将问题分解为更小的子问题，递归地解决子问题，然后将子问题的解组合起来得到原问题的解
- 分解(Divide): 将原问题分解为若干个规模较小但结构与原问题相似的子问题
- 解决(Conquer): 递归地解决这些子问题
- 合并(Combine): 将子问题的解合并为原问题的解

相关概念:
- 递归: 分治算法的核心，用于解决子问题
- 时间复杂度分析: 通常使用主定理(Master Theorem)来分析分治算法的时间复杂度
- 空间复杂度: 递归调用栈的空间消耗
- 分治 vs 动态规划: 分治算法的子问题是独立的，而动态规划的子问题有重叠

复杂度分析:
- 时间复杂度: 通常为 O(n log n)，具体取决于问题和实现
- 空间复杂度: 通常为 O(log n) 到 O(n)，取决于递归深度和合并步骤的空间需求
- 最坏情况: 取决于问题特性，例如快速排序的最坏情况为 O(n²)

工程意义:
- 在排序算法中广泛应用（归并排序、快速排序）
- 在搜索算法中应用（二分搜索）
- 在大数据处理中应用（MapReduce的思想基础）
- 在并行计算中应用（子问题可以并行处理）

架构关联:
- 影响系统的处理效率和可扩展性
- 在分布式系统中，分治思想是MapReduce等框架的基础
- 在多核处理器上，分治算法可以充分利用并行计算能力

注意:
- 这是教学实现，工业级实现可能会有更多优化
- 对于某些问题，分治算法可能不是最优选择，需要根据具体情况分析
"""

import math


def merge_sort(arr):
    """
    归并排序 - 经典分治算法
    时间复杂度: O(n log n)
    空间复杂度: O(n)
    """
    if len(arr) <= 1:
        return arr
    
    # 分解: 将数组分为两半
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    
    # 合并: 将两个有序数组合并为一个有序数组
    return merge(left, right)

def merge(left, right):
    """合并两个有序数组"""
    result = []
    i = j = 0
    
    # 比较两个数组的元素，按顺序放入结果数组
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    
    # 将剩余元素添加到结果数组
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def quick_sort(arr):
    """
    快速排序 - 经典分治算法
    时间复杂度: 平均 O(n log n)，最坏 O(n²)
    空间复杂度: O(log n)
    """
    if len(arr) <= 1:
        return arr
    
    # 选择 pivot
    pivot = arr[len(arr) // 2]
    
    # 分解: 将数组分为小于、等于和大于 pivot 的三部分
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    
    # 递归解决子问题并合并
    return quick_sort(left) + middle + quick_sort(right)


def binary_search(arr, target):
    """
    二分搜索 - 分治思想的应用
    时间复杂度: O(log n)
    空间复杂度: O(1)（迭代实现）或 O(log n)（递归实现）
    """
    left, right = 0, len(arr) - 1
    
    while left <= right:
        mid = left + (right - left) // 2  # 避免整数溢出
        
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    
    return -1  # 未找到目标


def binary_search_recursive(arr, target, left, right):
    """
    递归实现的二分搜索
    """
    if left > right:
        return -1
    
    mid = left + (right - left) // 2
    
    if arr[mid] == target:
        return mid
    elif arr[mid] < target:
        return binary_search_recursive(arr, target, mid + 1, right)
    else:
        return binary_search_recursive(arr, target, left, mid - 1)


def multiply_large_numbers(x, y):
    """
    大整数乘法 - 分治算法
    时间复杂度: O(n^log2(3)) ≈ O(n^1.585)
    """
    # 将数字转换为字符串以便处理
    x_str = str(x)
    y_str = str(y)
    
    # 基本情况
    if len(x_str) == 1 or len(y_str) == 1:
        return x * y
    
    n = max(len(x_str), len(y_str))
    m = n // 2
    
    # 分解数字
    a = int(x_str[:-m]) if len(x_str) > m else 0
    b = int(x_str[-m:])
    c = int(y_str[:-m]) if len(y_str) > m else 0
    d = int(y_str[-m:])
    
    # 递归计算子问题
    ac = multiply_large_numbers(a, c)
    ad = multiply_large_numbers(a, d)
    bc = multiply_large_numbers(b, c)
    bd = multiply_large_numbers(b, d)
    
    # 合并结果: ac * 10^(2m) + (ad + bc) * 10^m + bd
    return ac * 10**(2*m) + (ad + bc) * 10**m + bd


def strassen_matrix_multiply(A, B):
    """
    Strassen矩阵乘法 - 分治算法
    时间复杂度: O(n^log2(7)) ≈ O(n^2.807)
    传统矩阵乘法时间复杂度: O(n^3)
    """
    n = len(A)
    
    # 基本情况
    if n == 1:
        return [[A[0][0] * B[0][0]]]
    
    # 分解矩阵
    mid = n // 2
    
    A11 = [[A[i][j] for j in range(mid)] for i in range(mid)]
    A12 = [[A[i][j] for j in range(mid, n)] for i in range(mid)]
    A21 = [[A[i][j] for j in range(mid)] for i in range(mid, n)]
    A22 = [[A[i][j] for j in range(mid, n)] for i in range(mid, n)]
    
    B11 = [[B[i][j] for j in range(mid)] for i in range(mid)]
    B12 = [[B[i][j] for j in range(mid, n)] for i in range(mid)]
    B21 = [[B[i][j] for j in range(mid)] for i in range(mid, n)]
    B22 = [[B[i][j] for j in range(mid, n)] for i in range(mid, n)]
    
    # 计算7个中间矩阵
    M1 = strassen_matrix_multiply(add_matrices(A11, A22), add_matrices(B11, B22))
    M2 = strassen_matrix_multiply(add_matrices(A21, A22), B11)
    M3 = strassen_matrix_multiply(A11, subtract_matrices(B12, B22))
    M4 = strassen_matrix_multiply(A22, subtract_matrices(B21, B11))
    M5 = strassen_matrix_multiply(add_matrices(A11, A12), B22)
    M6 = strassen_matrix_multiply(subtract_matrices(A21, A11), add_matrices(B11, B12))
    M7 = strassen_matrix_multiply(subtract_matrices(A12, A22), add_matrices(B21, B22))
    
    # 合并结果
    C11 = add_matrices(subtract_matrices(add_matrices(M1, M4), M5), M7)
    C12 = add_matrices(M3, M5)
    C21 = add_matrices(M2, M4)
    C22 = add_matrices(subtract_matrices(add_matrices(M1, M3), M2), M6)
    
    # 构建最终矩阵
    C = [[0 for _ in range(n)] for _ in range(n)]
    for i in range(mid):
        for j in range(mid):
            C[i][j] = C11[i][j]
            C[i][j + mid] = C12[i][j]
            C[i + mid][j] = C21[i][j]
            C[i + mid][j + mid] = C22[i][j]
    
    return C

def add_matrices(A, B):
    """矩阵加法"""
    n = len(A)
    return [[A[i][j] + B[i][j] for j in range(n)] for i in range(n)]

def subtract_matrices(A, B):
    """矩阵减法"""
    n = len(A)
    return [[A[i][j] - B[i][j] for j in range(n)] for i in range(n)]


def closest_pair(points):
    """
    最近点对问题 - 分治算法
    时间复杂度: O(n log n)
    """
    # 按x坐标排序
    points.sort(key=lambda p: p[0])
    return closest_pair_helper(points)

def closest_pair_helper(points):
    n = len(points)
    
    # 基本情况
    if n <= 3:
        return brute_force_closest(points)
    
    # 分解
    mid = n // 2
    mid_point = points[mid]
    
    # 递归解决左右两部分
    left_min = closest_pair_helper(points[:mid])
    right_min = closest_pair_helper(points[mid:])
    
    # 合并: 找到跨中线的最近点对
    min_dist = min(left_min, right_min)
    strip = [p for p in points if abs(p[0] - mid_point[0]) < min_dist]
    strip_min = strip_closest(strip, min_dist)
    
    return min(min_dist, strip_min)

def brute_force_closest(points):
    """暴力法计算最近点对"""
    min_dist = float('inf')
    n = len(points)
    
    for i in range(n):
        for j in range(i + 1, n):
            dist = distance(points[i], points[j])
            if dist < min_dist:
                min_dist = dist
    
    return min_dist

def strip_closest(strip, min_dist):
    """寻找跨中线的最近点对"""
    min_dist = min_dist
    strip.sort(key=lambda p: p[1])  # 按y坐标排序
    n = len(strip)
    
    for i in range(n):
        j = i + 1
        # 只需要检查y坐标相差小于min_dist的点
        while j < n and (strip[j][1] - strip[i][1]) < min_dist:
            dist = distance(strip[i], strip[j])
            if dist < min_dist:
                min_dist = dist
            j += 1
    
    return min_dist

def distance(p1, p2):
    """计算两点之间的距离"""
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)


# 错误示例与常见误区
def incorrect_merge_sort():
    """
    错误示例：归并排序的错误实现
    问题：在合并过程中没有正确处理剩余元素
    """
    def faulty_merge_sort(arr):
        if len(arr) <= 1:
            return arr
        
        mid = len(arr) // 2
        left = faulty_merge_sort(arr[:mid])
        right = faulty_merge_sort(arr[mid:])
        
        # 错误的合并实现
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        # 缺少处理剩余元素的代码
        return result
    
    # 测试
    test_arr = [38, 27, 43, 3, 9, 82, 10]
    print("错误的归并排序结果:", faulty_merge_sort(test_arr))
    print("正确的归并排序结果:", merge_sort(test_arr))

def quick_sort_worst_case():
    """
    错误示例：快速排序的最坏情况
    问题：当数组已经有序时，快速排序的时间复杂度退化为O(n²)
    """
    # 有序数组
    sorted_arr = list(range(10000))
    
    import time
    start = time.time()
    quick_sort(sorted_arr)
    end = time.time()
    print(f"快速排序有序数组耗时: {end - start:.6f}秒")


def main():
    """示例运行"""
    # 测试归并排序
    arr = [38, 27, 43, 3, 9, 82, 10]
    print("归并排序前:", arr)
    print("归并排序后:", merge_sort(arr))
    
    # 测试快速排序
    arr = [38, 27, 43, 3, 9, 82, 10]
    print("\n快速排序前:", arr)
    print("快速排序后:", quick_sort(arr))
    
    # 测试二分搜索
    sorted_arr = [3, 9, 10, 27, 38, 43, 82]
    target = 27
    print("\n二分搜索:")
    print(f"在{sorted_arr}中查找{target}，索引为:", binary_search(sorted_arr, target))
    print(f"递归二分搜索结果:", binary_search_recursive(sorted_arr, target, 0, len(sorted_arr)-1))
    
    # 测试大整数乘法
    x = 123456789
    y = 987654321
    print("\n大整数乘法:")
    print(f"{x} * {y} = {multiply_large_numbers(x, y)}")
    print(f"验证: {x * y}")
    
    # 测试Strassen矩阵乘法
    A = [[1, 2], [3, 4]]
    B = [[5, 6], [7, 8]]
    print("\nStrassen矩阵乘法:")
    print("矩阵A:", A)
    print("矩阵B:", B)
    print("结果:", strassen_matrix_multiply(A, B))
    
    # 测试最近点对
    points = [(0, 0), (1, 1), (2, 2), (3, 3), (1.5, 1.5)]
    print("\n最近点对:")
    print(f"点集: {points}")
    print(f"最近距离: {closest_pair(points):.6f}")
    
    # 测试错误示例
    print("\n错误示例测试:")
    incorrect_merge_sort()


if __name__ == "__main__":
    main()


"""
性能分析:
- 归并排序:
  - 时间复杂度: O(n log n)，无论输入如何
  - 空间复杂度: O(n)，需要额外的存储空间
  - 优点: 稳定排序，时间复杂度稳定
  - 缺点: 需要额外的存储空间

- 快速排序:
  - 时间复杂度: 平均 O(n log n)，最坏 O(n²)
  - 空间复杂度: O(log n)，递归调用栈
  - 优点: 原地排序，平均情况下性能优异
  - 缺点: 最坏情况性能差，不稳定

- 二分搜索:
  - 时间复杂度: O(log n)
  - 空间复杂度: O(1)（迭代）或 O(log n)（递归）
  - 优点: 搜索速度快
  - 缺点: 要求数组有序

- 大整数乘法:
  - 时间复杂度: O(n^log2(3)) ≈ O(n^1.585)
  - 传统乘法时间复杂度: O(n²)
  - 优点: 对于大整数乘法更高效

- Strassen矩阵乘法:
  - 时间复杂度: O(n^log2(7)) ≈ O(n^2.807)
  - 传统矩阵乘法时间复杂度: O(n^3)
  - 优点: 对于大型矩阵乘法更高效
  - 缺点: 实现复杂，对于小型矩阵可能不如传统方法

- 最近点对:
  - 时间复杂度: O(n log n)
  - 暴力法时间复杂度: O(n²)
  - 优点: 大幅提高了计算效率

工程应用场景:
1. 排序算法:
   - 归并排序: 适用于需要稳定排序的场景
   - 快速排序: 适用于大多数排序场景，是许多语言标准库的默认排序算法

2. 搜索算法:
   - 二分搜索: 适用于有序数据的快速查找
   - 应用于数据库索引、字典查找等

3. 大数据处理:
   - MapReduce: 基于分治思想的分布式计算框架
   - 用于处理大规模数据集

4. 并行计算:
   - 分治算法天然适合并行处理
   - 子问题可以在不同的处理单元上并行执行

5. 图像处理:
   - 分治算法用于图像分割和处理
   - 例如，图像压缩、边缘检测等

6. 编译器优化:
   - 分治思想用于代码分析和优化

架构视角总结:
- 分治算法在系统设计中的价值:
  - 提高处理效率: 通过将大问题分解为小问题，减少了时间复杂度
  - 提高可扩展性: 子问题可以并行处理，适合分布式系统
  - 提高代码可读性: 分治算法的递归实现通常更简洁易懂

- 在分布式系统中:
  - MapReduce框架是分治思想的典型应用
  - 将大规模数据处理任务分解为多个小任务，在不同节点上并行处理

- 在多核处理器上:
  - 分治算法可以充分利用多核处理能力
  - 提高系统的整体性能

- 注意事项:
  - 递归深度: 过深的递归可能导致栈溢出
  - 内存使用: 某些分治算法需要额外的存储空间
  - 并行开销: 并行处理的开销可能超过分治带来的好处

面试问法:
1. 解释分治算法的基本思想和步骤
2. 分析归并排序和快速排序的时间复杂度和空间复杂度
3. 如何优化快速排序的最坏情况性能
4. 二分搜索的应用场景和时间复杂度
5. 分治算法在MapReduce中的应用
6. Strassen矩阵乘法的时间复杂度分析
7. 最近点对问题的分治解决方案
8. 分治算法与动态规划的区别

延伸学习建议:
1. 学习主定理(Master Theorem)，用于分析分治算法的时间复杂度
2. 学习并行分治算法的实现
3. 了解MapReduce等基于分治思想的分布式计算框架
4. 学习更多分治算法的应用，如FFT(快速傅里叶变换)
5. 实践项目：实现一个基于分治思想的并行排序算法
6. 研究分治算法在机器学习中的应用，如决策树构建
"""
