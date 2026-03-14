"""
文件名: 01_array.py
主题: 数组

学习目标:
1. 理解数组的基本概念和特性
2. 掌握数组的基本操作
3. 理解数组在系统设计中的应用
4. 掌握动态数组的实现原理

核心概念详解:
- 数组：一种线性数据结构，用连续的内存空间存储相同类型的元素
- 索引：数组中元素的位置标识，从0开始
- 静态数组：大小固定的数组
- 动态数组：大小可以动态调整的数组

相关概念:
- 数组的随机访问：通过索引直接访问元素，时间复杂度O(1)
- 数组的插入和删除：需要移动元素，时间复杂度O(n)
- 数组的容量：数组可以存储的元素数量
- 数组的长度：数组当前存储的元素数量

复杂度分析:
- 访问：O(1)
- 搜索：O(n)
- 插入：O(n)
- 删除：O(n)

工程意义:
- 数组是最基础的数据结构，几乎所有编程语言都内置支持
- 数组在系统设计中广泛应用，如缓存、缓冲区、矩阵运算等
- 动态数组是许多高级数据结构的基础，如列表、栈、队列等

架构关联:
- 数组的连续内存布局使其在访问速度上具有优势
- 数组的固定大小特性在某些场景下可能成为限制
- 动态数组的实现需要考虑扩容策略和内存管理

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中，Python的list已经是动态数组的实现
"""

# 数组

## 什么是数组？

数组是一种线性数据结构，它使用连续的内存空间来存储相同类型的元素。数组的特点是：

1. **连续内存**：元素在内存中是连续存储的
2. **随机访问**：可以通过索引直接访问任意元素
3. **固定大小**：静态数组的大小在创建时确定
4. **相同类型**：所有元素具有相同的数据类型

## 数组的基本操作

### 访问元素

通过索引访问数组元素，时间复杂度为O(1)。

### 搜索元素

在数组中搜索特定元素，最坏情况下需要遍历整个数组，时间复杂度为O(n)。

### 插入元素

在数组中间插入元素需要移动后续元素，时间复杂度为O(n)。

### 删除元素

删除数组中间的元素也需要移动后续元素，时间复杂度为O(n)。

## 静态数组与动态数组

### 静态数组

静态数组的大小在创建时确定，之后不能改变。如果需要存储更多元素，需要创建一个新的更大的数组，并将原有元素复制过去。

### 动态数组

动态数组可以根据需要自动调整大小。当数组容量不足时，会创建一个更大的数组，并将原有元素复制过去。

## 动态数组的实现

下面是一个简单的动态数组实现：

```python
class DynamicArray:
    def __init__(self, capacity=10):
        """
        初始化动态数组
        capacity: 初始容量
        """
        self.capacity = capacity
        self.size = 0
        self.array = [None] * capacity
    
    def __getitem__(self, index):
        """
        获取指定索引的元素
        时间复杂度：O(1)
        """
        if index < 0 or index >= self.size:
            raise IndexError("Index out of range")
        return self.array[index]
    
    def __setitem__(self, index, value):
        """
        设置指定索引的元素
        时间复杂度：O(1)
        """
        if index < 0 or index >= self.size:
            raise IndexError("Index out of range")
        self.array[index] = value
    
    def append(self, value):
        """
        在数组末尾添加元素
        均摊时间复杂度：O(1)
        """
        if self.size == self.capacity:
            # 扩容，通常扩容为原来的2倍
            self._resize(self.capacity * 2)
        self.array[self.size] = value
        self.size += 1
    
    def insert(self, index, value):
        """
        在指定位置插入元素
        时间复杂度：O(n)
        """
        if index < 0 or index > self.size:
            raise IndexError("Index out of range")
        
        if self.size == self.capacity:
            self._resize(self.capacity * 2)
        
        # 移动后续元素
        for i in range(self.size, index, -1):
            self.array[i] = self.array[i-1]
        
        self.array[index] = value
        self.size += 1
    
    def remove(self, index):
        """
        删除指定位置的元素
        时间复杂度：O(n)
        """
        if index < 0 or index >= self.size:
            raise IndexError("Index out of range")
        
        # 移动后续元素
        for i in range(index, self.size - 1):
            self.array[i] = self.array[i+1]
        
        self.size -= 1
        
        # 当元素数量小于容量的1/4时，缩容为原来的1/2
        if self.size > 0 and self.size == self.capacity // 4:
            self._resize(self.capacity // 2)
    
    def _resize(self, new_capacity):
        """
        调整数组容量
        时间复杂度：O(n)
        """
        new_array = [None] * new_capacity
        for i in range(self.size):
            new_array[i] = self.array[i]
        self.array = new_array
        self.capacity = new_capacity
    
    def __len__(self):
        """
        返回数组长度
        """
        return self.size
    
    def __str__(self):
        """
        返回数组的字符串表示
        """
        return str([self.array[i] for i in range(self.size)])
```

## 数组的工程应用

### 应用场景

1. **缓存系统**：使用数组作为缓存的底层存储
2. **缓冲区**：在I/O操作中使用数组作为缓冲区
3. **矩阵运算**：在科学计算中使用二维数组表示矩阵
4. **哈希表**：使用数组作为哈希表的底层存储
5. **图的邻接矩阵表示**：使用二维数组表示图的邻接关系

### 实际应用示例

#### 示例1：滑动窗口最大值

```python
def max_sliding_window(nums, k):
    """
    给定一个数组 nums，有一个大小为 k 的滑动窗口从数组的最左侧移动到数组的最右侧。
    你只可以看到在滑动窗口内的 k 个数字。滑动窗口每次只向右移动一位。
    返回滑动窗口中的最大值。
    
    时间复杂度：O(n)
    空间复杂度：O(k)
    """
    from collections import deque
    if not nums:
        return []
    
    result = []
    window = deque()  # 存储索引
    
    for i, num in enumerate(nums):
        # 移除窗口外的元素
        while window and window[0] < i - k + 1:
            window.popleft()
        
        # 移除比当前元素小的元素，因为它们不可能是最大值
        while window and nums[window[-1]] < num:
            window.pop()
        
        window.append(i)
        
        # 当窗口大小达到k时，开始记录结果
        if i >= k - 1:
            result.append(nums[window[0]])
    
    return result
```

#### 示例2：两数之和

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

## 常见错误与误区

1. **数组越界**：访问超出数组范围的索引
2. **忘记更新数组长度**：在插入或删除元素后忘记更新size
3. **扩容策略不当**：扩容倍数选择不当可能导致频繁扩容或内存浪费
4. **忽略缩容**：只考虑扩容，忽略缩容可能导致内存浪费
5. **误用静态数组**：在需要动态调整大小的场景下使用静态数组

## 架构师视角

作为架构师，你需要：

1. **选择合适的数组实现**：根据具体场景选择静态数组或动态数组
2. **设计合理的扩容策略**：平衡时间复杂度和空间复杂度
3. **考虑内存布局**：在性能敏感的场景下，考虑数组的内存布局对缓存的影响
4. **优化数组操作**：对于频繁的插入和删除操作，考虑使用链表等其他数据结构
5. **理解数组在系统中的应用**：如在缓存、缓冲区等系统组件中的使用

## 面试可能的问题

1. 解释数组的特性和优缺点
2. 动态数组的实现原理是什么？
3. 数组的时间复杂度分析
4. 如何优化数组的插入和删除操作？
5. 数组在系统设计中的应用场景

## 延伸学习建议

1. 学习多维数组的应用
2. 研究数组在不同编程语言中的实现差异
3. 学习数组的优化技术，如SIMD指令
4. 了解数组在GPU编程中的应用
5. 实践实现各种基于数组的算法

# 示例运行

if __name__ == "__main__":
    # 测试动态数组
    print("测试动态数组:")
    arr = DynamicArray()
    
    # 添加元素
    for i in range(15):
        arr.append(i)
    print(f"添加15个元素后: {arr}")
    print(f"容量: {arr.capacity}, 大小: {len(arr)}")
    
    # 访问元素
    print(f"访问索引5的元素: {arr[5]}")
    
    # 修改元素
    arr[5] = 99
    print(f"修改索引5的元素后: {arr}")
    
    # 插入元素
    arr.insert(3, 100)
    print(f"在索引3插入100后: {arr}")
    
    # 删除元素
    arr.remove(7)
    print(f"删除索引7的元素后: {arr}")
    print(f"容量: {arr.capacity}, 大小: {len(arr)}")
    
    # 测试滑动窗口最大值
    print("\n测试滑动窗口最大值:")
    nums = [1, 3, -1, -3, 5, 3, 6, 7]
    k = 3
    result = max_sliding_window(nums, k)
    print(f"输入: {nums}, k={k}")
    print(f"输出: {result}")
    
    # 测试两数之和
    print("\n测试两数之和:")
    nums = [2, 7, 11, 15]
    target = 9
    result = two_sum(nums, target)
    print(f"输入: {nums}, target={target}")
    print(f"输出: {result}")