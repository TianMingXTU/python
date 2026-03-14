"""
文件名: 02_binary_search.py
主题: 二分查找

学习目标:
1. 理解二分查找的基本原理
2. 掌握二分查找的实现
3. 理解二分查找的时间复杂度和空间复杂度
4. 掌握二分查找的适用场景
5. 理解二分查找在系统设计中的应用

核心概念详解:
- 二分查找：一种在有序数组中查找特定元素的高效算法
- 有序数组：元素按照特定顺序排列的数组
- 中间元素：数组中间位置的元素
- 搜索空间：当前正在搜索的数组范围

相关概念:
- 左闭右闭区间：搜索范围包含左右边界
- 左闭右开区间：搜索范围包含左边界，不包含右边界
- 递归二分查找：使用递归实现的二分查找
- 迭代二分查找：使用循环实现的二分查找

复杂度分析:
- 时间复杂度：O(log n)
- 空间复杂度：O(1)（迭代实现），O(log n)（递归实现）

工程意义:
- 二分查找是一种高效的搜索算法，在有序数据中查找元素时性能优异
- 二分查找在数据库索引、搜索引擎等系统中广泛应用
- 二分查找是许多其他算法的基础

架构关联:
- 二分查找在数据库的B树索引中用于快速定位数据
- 二分查找在缓存系统中用于快速查找缓存项
- 架构师需要理解二分查找的原理以设计高效的搜索系统

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中，Python的bisect模块已经实现了二分查找
"""

# 二分查找

## 什么是二分查找？

二分查找是一种在有序数组中查找特定元素的高效算法。它的基本思想是：

1. 将查找区间初始化为整个数组
2. 找到区间的中间元素
3. 将中间元素与目标值比较
4. 如果中间元素等于目标值，查找成功
5. 如果中间元素大于目标值，在左半区间继续查找
6. 如果中间元素小于目标值，在右半区间继续查找
7. 重复步骤2-6，直到找到目标值或确定目标值不存在

## 二分查找的实现

### 1. 迭代实现（左闭右闭区间）

```python
def binary_search(arr, target):
    """
    二分查找（迭代实现，左闭右闭区间）
    时间复杂度：O(log n)
    空间复杂度：O(1)
    """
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
```

### 2. 递归实现（左闭右闭区间）

```python
def binary_search_recursive(arr, target, left, right):
    """
    二分查找（递归实现，左闭右闭区间）
    时间复杂度：O(log n)
    空间复杂度：O(log n)
    """
    if left > right:
        return -1
    mid = (left + right) // 2
    if arr[mid] == target:
        return mid
    elif arr[mid] < target:
        return binary_search_recursive(arr, target, mid + 1, right)
    else:
        return binary_search_recursive(arr, target, left, mid - 1)

# 调用方式
def binary_search_recursive_wrapper(arr, target):
    return binary_search_recursive(arr, target, 0, len(arr) - 1)
```

### 3. 左闭右开区间实现

```python
def binary_search_left_open_right_open(arr, target):
    """
    二分查找（左闭右开区间）
    时间复杂度：O(log n)
    空间复杂度：O(1)
    """
    left, right = 0, len(arr)
    while left < right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid
    return -1
```

## 二分查找的变体

### 1. 查找第一个等于目标值的元素

```python
def find_first_occurrence(arr, target):
    """
    查找第一个等于目标值的元素
    时间复杂度：O(log n)
    """
    left, right = 0, len(arr) - 1
    result = -1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            result = mid
            right = mid - 1  # 继续在左半区间查找
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return result
```

### 2. 查找最后一个等于目标值的元素

```python
def find_last_occurrence(arr, target):
    """
    查找最后一个等于目标值的元素
    时间复杂度：O(log n)
    """
    left, right = 0, len(arr) - 1
    result = -1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            result = mid
            left = mid + 1  # 继续在右半区间查找
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return result
```

### 3. 查找第一个大于等于目标值的元素

```python
def find_first_ge(arr, target):
    """
    查找第一个大于等于目标值的元素
    时间复杂度：O(log n)
    """
    left, right = 0, len(arr) - 1
    result = -1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] >= target:
            result = mid
            right = mid - 1  # 继续在左半区间查找
        else:
            left = mid + 1
    return result
```

### 4. 查找最后一个小于等于目标值的元素

```python
def find_last_le(arr, target):
    """
    查找最后一个小于等于目标值的元素
    时间复杂度：O(log n)
    """
    left, right = 0, len(arr) - 1
    result = -1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] <= target:
            result = mid
            left = mid + 1  # 继续在右半区间查找
        else:
            right = mid - 1
    return result
```

## 二分查找的工程应用

### 应用场景

1. **数据库索引**：在B树、B+树等索引结构中使用二分查找
2. **搜索引擎**：在有序索引中查找关键词
3. **缓存系统**：在有序缓存键中查找缓存项
4. **数值计算**：如牛顿迭代法求平方根
5. **游戏开发**：如二分查找在游戏AI中的应用

### 实际应用示例

#### 示例1：平方根计算

```python
def sqrt(x):
    """
    计算x的平方根（整数部分）
    使用二分查找
    
    时间复杂度：O(log x)
    """
    if x < 0:
        return -1
    if x == 0 or x == 1:
        return x
    
    left, right = 1, x
    result = 0
    while left <= right:
        mid = (left + right) // 2
        square = mid * mid
        if square == x:
            return mid
        elif square < x:
            result = mid
            left = mid + 1
        else:
            right = mid - 1
    return result
```

#### 示例2：搜索旋转排序数组

```python
def search_rotated_sorted_array(nums, target):
    """
    在旋转排序数组中查找目标值
    
    时间复杂度：O(log n)
    """
    left, right = 0, len(nums) - 1
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] == target:
            return mid
        
        # 左半部分有序
        if nums[left] <= nums[mid]:
            if nums[left] <= target < nums[mid]:
                right = mid - 1
            else:
                left = mid + 1
        # 右半部分有序
        else:
            if nums[mid] < target <= nums[right]:
                left = mid + 1
            else:
                right = mid - 1
    return -1
```

#### 示例3：查找峰值元素

```python
def find_peak_element(nums):
    """
    查找峰值元素
    
    时间复杂度：O(log n)
    """
    left, right = 0, len(nums) - 1
    while left < right:
        mid = (left + right) // 2
        if nums[mid] > nums[mid + 1]:
            right = mid
        else:
            left = mid + 1
    return left
```

## 常见错误与误区

1. **边界条件处理错误**：在循环条件或边界更新时出错
2. **整数溢出**：在计算mid时，(left + right)可能导致整数溢出
3. **数组未排序**：在未排序的数组中使用二分查找
4. **递归深度过大**：在递归实现中，递归深度可能导致栈溢出
5. **变体实现错误**：在实现二分查找的变体时逻辑错误

## 架构师视角

作为架构师，你需要：

1. **选择合适的查找算法**：根据数据是否有序选择合适的查找算法
2. **优化二分查找的实现**：根据具体场景选择迭代或递归实现
3. **理解二分查找在系统中的应用**：如在数据库索引、缓存系统等中的使用
4. **考虑并行化**：在大规模数据中考虑并行二分查找
5. **设计基于二分查找的系统**：如高效的搜索系统

## 面试可能的问题

1. 解释二分查找的基本原理
2. 二分查找的时间复杂度和空间复杂度
3. 如何处理二分查找中的边界条件
4. 二分查找的变体有哪些？
5. 二分查找在系统设计中的应用场景
6. 如何在旋转排序数组中使用二分查找？

## 延伸学习建议

1. 学习二分查找在各种变体场景中的应用
2. 研究二分查找在多维空间中的扩展
3. 学习基于二分查找的算法，如二分答案法
4. 了解二分查找在并行计算中的应用
5. 实践实现各种二分查找的变体

# 示例运行

if __name__ == "__main__":
    # 测试二分查找
    test_arr = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
    target = 11
    print(f"测试数组: {test_arr}")
    print(f"查找目标: {target}")
    
    # 测试迭代实现
    result = binary_search(test_arr, target)
    print(f"迭代实现结果: {result}")
    
    # 测试递归实现
    result_recursive = binary_search_recursive_wrapper(test_arr, target)
    print(f"递归实现结果: {result_recursive}")
    
    # 测试左闭右开区间实现
    result_open = binary_search_left_open_right_open(test_arr, target)
    print(f"左闭右开区间实现结果: {result_open}")
    
    # 测试查找第一个等于目标值的元素
    test_arr_duplicates = [1, 2, 2, 2, 3, 4, 5]
    target_duplicate = 2
    print(f"\n测试数组（有重复元素）: {test_arr_duplicates}")
    print(f"查找目标: {target_duplicate}")
    first_occurrence = find_first_occurrence(test_arr_duplicates, target_duplicate)
    print(f"第一个出现的位置: {first_occurrence}")
    
    # 测试查找最后一个等于目标值的元素
    last_occurrence = find_last_occurrence(test_arr_duplicates, target_duplicate)
    print(f"最后一个出现的位置: {last_occurrence}")
    
    # 测试查找第一个大于等于目标值的元素
    target_ge = 2
    first_ge = find_first_ge(test_arr_duplicates, target_ge)
    print(f"第一个大于等于{target_ge}的元素位置: {first_ge}")
    
    # 测试查找最后一个小于等于目标值的元素
    target_le = 2
    last_le = find_last_le(test_arr_duplicates, target_le)
    print(f"最后一个小于等于{target_le}的元素位置: {last_le}")
    
    # 测试平方根计算
    x = 16
    print(f"\n计算{int(x)}的平方根: {sqrt(x)}")
    
    # 测试搜索旋转排序数组
    rotated_arr = [4, 5, 6, 7, 0, 1, 2]
    target_rotated = 0
    print(f"\n旋转排序数组: {rotated_arr}")
    print(f"查找目标: {target_rotated}")
    result_rotated = search_rotated_sorted_array(rotated_arr, target_rotated)
    print(f"结果位置: {result_rotated}")
    
    # 测试查找峰值元素
    peak_arr = [1, 2, 3, 1]
    print(f"\n数组: {peak_arr}")
    peak_index = find_peak_element(peak_arr)
    print(f"峰值元素位置: {peak_index}, 值: {peak_arr[peak_index]}")