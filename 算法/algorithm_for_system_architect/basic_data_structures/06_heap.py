"""
文件名: 06_heap.py
主题: 堆

学习目标:
1. 理解堆的基本概念和特性
2. 掌握堆的基本操作
3. 理解堆在系统设计中的应用
4. 掌握堆的实现方法

核心概念详解:
- 堆：一种特殊的完全二叉树，分为最大堆和最小堆
- 最大堆：每个节点的值都大于或等于其子节点的值
- 最小堆：每个节点的值都小于或等于其子节点的值
- 完全二叉树：除了最后一层，其他层的节点都被填满，且最后一层的节点从左到右依次排列

相关概念:
- 堆化：将一个无序数组转换为堆的过程
- 上浮：将节点向上调整以维持堆的性质
- 下沉：将节点向下调整以维持堆的性质
- 优先队列：基于堆实现的队列，优先级高的元素先出队

复杂度分析:
- 插入：O(log n)
- 删除堆顶：O(log n)
- 构建堆：O(n)
- 查看堆顶：O(1)

工程意义:
- 堆在优先队列、任务调度、图算法等场景中广泛应用
- 堆是实现优先队列的高效数据结构
- 堆在系统的资源调度中起着重要作用

架构关联:
- 堆在操作系统的进程调度中用于优先级调度
- 堆在分布式系统的任务调度中用于负载均衡
- 架构师需要理解堆的工作原理以设计高效的调度系统

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中，Python的heapq模块已经实现了最小堆
"""

# 堆

## 什么是堆？

堆是一种特殊的完全二叉树，它具有以下特性：

1. **结构性**：堆是一棵完全二叉树
2. **有序性**：
   - 最大堆：每个节点的值都大于或等于其子节点的值
   - 最小堆：每个节点的值都小于或等于其子节点的值

堆通常用数组来实现，对于数组中的第i个元素：
- 左子节点的索引为 2i + 1
- 右子节点的索引为 2i + 2
- 父节点的索引为 (i - 1) // 2

## 堆的基本操作

### 插入（Insert）

将元素添加到堆的末尾，然后通过上浮操作维持堆的性质。

### 删除堆顶（Extract Max/Min）

移除堆顶元素，将堆的最后一个元素移到堆顶，然后通过下沉操作维持堆的性质。

### 构建堆（Build Heap）

将一个无序数组转换为堆。

### 堆化（Heapify）

调整堆的结构以维持堆的性质。

## 堆的实现

### 最大堆的实现

```python
class MaxHeap:
    def __init__(self):
        """
        初始化最大堆
        """
        self.heap = []
    
    def _parent(self, index):
        """
        获取父节点的索引
        """
        return (index - 1) // 2
    
    def _left_child(self, index):
        """
        获取左子节点的索引
        """
        return 2 * index + 1
    
    def _right_child(self, index):
        """
        获取右子节点的索引
        """
        return 2 * index + 2
    
    def _swap(self, i, j):
        """
        交换两个节点的值
        """
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
    
    def _heapify_up(self, index):
        """
        上浮操作，维持堆的性质
        时间复杂度：O(log n)
        """
        parent = self._parent(index)
        if index > 0 and self.heap[index] > self.heap[parent]:
            self._swap(index, parent)
            self._heapify_up(parent)
    
    def _heapify_down(self, index):
        """
        下沉操作，维持堆的性质
        时间复杂度：O(log n)
        """
        largest = index
        left = self._left_child(index)
        right = self._right_child(index)
        
        if left < len(self.heap) and self.heap[left] > self.heap[largest]:
            largest = left
        if right < len(self.heap) and self.heap[right] > self.heap[largest]:
            largest = right
        
        if largest != index:
            self._swap(index, largest)
            self._heapify_down(largest)
    
    def insert(self, value):
        """
        插入元素
        时间复杂度：O(log n)
        """
        self.heap.append(value)
        self._heapify_up(len(self.heap) - 1)
    
    def extract_max(self):
        """
        提取堆顶元素（最大值）
        时间复杂度：O(log n)
        """
        if len(self.heap) == 0:
            raise Exception("Heap is empty")
        if len(self.heap) == 1:
            return self.heap.pop()
        
        max_value = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._heapify_down(0)
        return max_value
    
    def get_max(self):
        """
        获取堆顶元素（最大值）
        时间复杂度：O(1)
        """
        if len(self.heap) == 0:
            raise Exception("Heap is empty")
        return self.heap[0]
    
    def size(self):
        """
        返回堆的大小
        时间复杂度：O(1)
        """
        return len(self.heap)
    
    def is_empty(self):
        """
        检查堆是否为空
        时间复杂度：O(1)
        """
        return len(self.heap) == 0
    
    @classmethod
    def build_heap(cls, array):
        """
        从数组构建堆
        时间复杂度：O(n)
        """
        heap = cls()
        heap.heap = array.copy()
        # 从最后一个非叶子节点开始下沉
        for i in range((len(array) // 2) - 1, -1, -1):
            heap._heapify_down(i)
        return heap
    
    def __str__(self):
        """
        返回堆的字符串表示
        """
        return str(self.heap)
```

### 最小堆的实现

```python
class MinHeap:
    def __init__(self):
        """
        初始化最小堆
        """
        self.heap = []
    
    def _parent(self, index):
        """
        获取父节点的索引
        """
        return (index - 1) // 2
    
    def _left_child(self, index):
        """
        获取左子节点的索引
        """
        return 2 * index + 1
    
    def _right_child(self, index):
        """
        获取右子节点的索引
        """
        return 2 * index + 2
    
    def _swap(self, i, j):
        """
        交换两个节点的值
        """
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
    
    def _heapify_up(self, index):
        """
        上浮操作，维持堆的性质
        时间复杂度：O(log n)
        """
        parent = self._parent(index)
        if index > 0 and self.heap[index] < self.heap[parent]:
            self._swap(index, parent)
            self._heapify_up(parent)
    
    def _heapify_down(self, index):
        """
        下沉操作，维持堆的性质
        时间复杂度：O(log n)
        """
        smallest = index
        left = self._left_child(index)
        right = self._right_child(index)
        
        if left < len(self.heap) and self.heap[left] < self.heap[smallest]:
            smallest = left
        if right < len(self.heap) and self.heap[right] < self.heap[smallest]:
            smallest = right
        
        if smallest != index:
            self._swap(index, smallest)
            self._heapify_down(smallest)
    
    def insert(self, value):
        """
        插入元素
        时间复杂度：O(log n)
        """
        self.heap.append(value)
        self._heapify_up(len(self.heap) - 1)
    
    def extract_min(self):
        """
        提取堆顶元素（最小值）
        时间复杂度：O(log n)
        """
        if len(self.heap) == 0:
            raise Exception("Heap is empty")
        if len(self.heap) == 1:
            return self.heap.pop()
        
        min_value = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._heapify_down(0)
        return min_value
    
    def get_min(self):
        """
        获取堆顶元素（最小值）
        时间复杂度：O(1)
        """
        if len(self.heap) == 0:
            raise Exception("Heap is empty")
        return self.heap[0]
    
    def size(self):
        """
        返回堆的大小
        时间复杂度：O(1)
        """
        return len(self.heap)
    
    def is_empty(self):
        """
        检查堆是否为空
        时间复杂度：O(1)
        """
        return len(self.heap) == 0
    
    @classmethod
    def build_heap(cls, array):
        """
        从数组构建堆
        时间复杂度：O(n)
        """
        heap = cls()
        heap.heap = array.copy()
        # 从最后一个非叶子节点开始下沉
        for i in range((len(array) // 2) - 1, -1, -1):
            heap._heapify_down(i)
        return heap
    
    def __str__(self):
        """
        返回堆的字符串表示
        """
        return str(self.heap)
```

## 堆的工程应用

### 应用场景

1. **优先队列**：基于堆实现的队列，优先级高的元素先出队
2. **任务调度**：操作系统中的进程调度
3. **图算法**：如Dijkstra最短路径算法
4. **堆排序**：一种高效的排序算法
5. **中位数查找**：使用两个堆（最大堆和最小堆）维护中位数
6. **Top K问题**：找出一组数据中最大的K个元素

### 实际应用示例

#### 示例1：优先队列

```python
class PriorityQueue:
    """
    基于最小堆实现的优先队列
    """
    def __init__(self):
        self.heap = MinHeap()
    
    def enqueue(self, item, priority):
        """
        入队操作
        时间复杂度：O(log n)
        """
        # 将优先级和元素一起存储，优先级作为比较的键
        self.heap.insert((priority, item))
    
    def dequeue(self):
        """
        出队操作，返回优先级最高的元素
        时间复杂度：O(log n)
        """
        if self.heap.is_empty():
            raise Exception("Queue is empty")
        priority, item = self.heap.extract_min()
        return item
    
    def is_empty(self):
        """
        检查队列是否为空
        """
        return self.heap.is_empty()
    
    def size(self):
        """
        返回队列大小
        """
        return self.heap.size()
```

#### 示例2：Top K问题

```python
def find_k_largest(nums, k):
    """
    找出数组中最大的k个元素
    
    时间复杂度：O(n log k)
    空间复杂度：O(k)
    """
    # 使用最小堆，维护k个最大元素
    min_heap = MinHeap()
    
    for num in nums:
        if min_heap.size() < k:
            min_heap.insert(num)
        elif num > min_heap.get_min():
            min_heap.extract_min()
            min_heap.insert(num)
    
    # 提取堆中的元素
    result = []
    while not min_heap.is_empty():
        result.append(min_heap.extract_min())
    
    # 由于是最小堆，结果需要反转
    return result[::-1]
```

#### 示例3：堆排序

```python
def heap_sort(arr):
    """
    堆排序
    
    时间复杂度：O(n log n)
    空间复杂度：O(1)
    """
    # 构建最大堆
    heap = MaxHeap.build_heap(arr)
    sorted_arr = []
    
    # 依次提取最大值
    while not heap.is_empty():
        sorted_arr.insert(0, heap.extract_max())
    
    return sorted_arr
```

## 堆与其他数据结构的对比

| 数据结构 | 插入时间 | 删除时间 | 查找时间 | 适用场景 |
|---------|---------|---------|---------|----------|
| 堆 | O(log n) | O(log n) | O(1)（仅堆顶） | 优先队列、Top K问题 |
| 二叉搜索树 | O(log n) | O(log n) | O(log n) | 有序数据的查找、插入、删除 |
| 数组 | O(n) | O(n) | O(1)（随机访问） | 随机访问、静态数据 |
| 链表 | O(1) | O(1) | O(n) | 频繁插入删除 |

## 常见错误与误区

1. **堆的性质维护**：在插入和删除操作后，忘记执行堆化操作
2. **索引计算错误**：在计算父节点和子节点索引时出错
3. **堆的类型混淆**：在需要最大堆的场景中使用了最小堆
4. **内存使用**：在处理大规模数据时，堆的内存使用可能成为问题
5. **时间复杂度理解**：错误理解堆操作的时间复杂度

## 架构师视角

作为架构师，你需要：

1. **选择合适的堆类型**：根据具体场景选择最大堆或最小堆
2. **理解堆的应用场景**：在任务调度、优先队列等场景中正确应用堆
3. **优化堆的实现**：根据具体需求优化堆的实现
4. **考虑并发安全**：在多线程环境中使用线程安全的堆实现
5. **理解堆在系统设计中的作用**：如在分布式系统的任务调度中

## 面试可能的问题

1. 解释堆的基本概念和特性
2. 最大堆和最小堆的区别
3. 堆的插入和删除操作的时间复杂度
4. 如何从数组构建堆
5. 堆在系统设计中的应用场景
6. 优先队列的实现原理

## 延伸学习建议

1. 学习堆在图算法中的应用，如Dijkstra算法
2. 研究堆在分布式系统中的应用
3. 学习斐波那契堆等高级堆结构
4. 了解堆在内存管理中的应用
5. 实践实现基于堆的各种算法

# 示例运行

if __name__ == "__main__":
    # 测试最大堆
    print("测试最大堆:")
    max_heap = MaxHeap()
    max_heap.insert(10)
    max_heap.insert(20)
    max_heap.insert(5)
    max_heap.insert(30)
    max_heap.insert(15)
    print(f"插入后堆: {max_heap}")
    print(f"堆顶元素: {max_heap.get_max()}")
    print(f"提取最大值: {max_heap.extract_max()}")
    print(f"提取后堆: {max_heap}")
    
    # 测试从数组构建堆
    print("\n测试从数组构建堆:")
    array = [3, 1, 6, 5, 2, 4]
    built_max_heap = MaxHeap.build_heap(array)
    print(f"原数组: {array}")
    print(f"构建的最大堆: {built_max_heap}")
    
    # 测试最小堆
    print("\n测试最小堆:")
    min_heap = MinHeap()
    min_heap.insert(10)
    min_heap.insert(20)
    min_heap.insert(5)
    min_heap.insert(30)
    min_heap.insert(15)
    print(f"插入后堆: {min_heap}")
    print(f"堆顶元素: {min_heap.get_min()}")
    print(f"提取最小值: {min_heap.extract_min()}")
    print(f"提取后堆: {min_heap}")
    
    # 测试优先队列
    print("\n测试优先队列:")
    pq = PriorityQueue()
    pq.enqueue("任务1", 3)
    pq.enqueue("任务2", 1)
    pq.enqueue("任务3", 5)
    pq.enqueue("任务4", 2)
    print(f"队列大小: {pq.size()}")
    while not pq.is_empty():
        print(f"出队: {pq.dequeue()}")
    
    # 测试Top K问题
    print("\n测试Top K问题:")
    nums = [3, 1, 6, 5, 2, 4, 8, 7]
    k = 3
    result = find_k_largest(nums, k)
    print(f"输入数组: {nums}")
    print(f"最大的{k}个元素: {result}")
    
    # 测试堆排序
    print("\n测试堆排序:")
    arr = [3, 1, 6, 5, 2, 4, 8, 7]
    sorted_arr = heap_sort(arr)
    print(f"原数组: {arr}")
    print(f"排序后: {sorted_arr}")