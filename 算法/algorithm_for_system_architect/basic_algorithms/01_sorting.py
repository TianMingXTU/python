"""
文件名: 01_sorting.py
主题: 排序算法

学习目标:
1. 理解各种排序算法的基本原理
2. 掌握排序算法的实现
3. 理解排序算法的时间复杂度和空间复杂度
4. 掌握排序算法的适用场景
5. 理解排序算法在系统设计中的应用

核心概念详解:
- 排序算法：将一组数据按照特定顺序排列的算法
- 稳定排序：相等元素的相对顺序在排序后保持不变
- 不稳定排序：相等元素的相对顺序在排序后可能改变
- 原地排序：不需要额外存储空间的排序算法
- 非原地排序：需要额外存储空间的排序算法

相关概念:
- 比较排序：通过比较元素大小进行排序的算法
- 非比较排序：不通过比较元素大小进行排序的算法
- 内部排序：所有数据都在内存中进行排序
- 外部排序：数据量超过内存，需要外部存储的排序

复杂度分析:
- 冒泡排序：时间O(n²)，空间O(1)
- 选择排序：时间O(n²)，空间O(1)
- 插入排序：时间O(n²)，空间O(1)
- 快速排序：平均时间O(n log n)，最坏O(n²)，空间O(log n)
- 归并排序：时间O(n log n)，空间O(n)
- 堆排序：时间O(n log n)，空间O(1)

工程意义:
- 排序算法是许多其他算法的基础
- 排序在数据库、搜索引擎、数据分析等系统中广泛应用
- 选择合适的排序算法对系统性能有重要影响

架构关联:
- 排序算法在数据库索引中用于构建有序索引
- 排序算法在分布式系统中用于数据合并
- 架构师需要理解排序算法的性能特性以选择合适的实现

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中，Python的sorted()函数已经实现了高效的排序算法
"""

# 排序算法

## 什么是排序算法？

排序算法是将一组数据按照特定顺序（如升序或降序）排列的算法。排序算法的性能直接影响系统的整体性能，因此选择合适的排序算法非常重要。

## 常见排序算法

### 1. 冒泡排序

冒泡排序是一种简单的排序算法，它重复地遍历要排序的数组，比较相邻的两个元素，如果它们的顺序错误就交换它们。

```python
def bubble_sort(arr):
    """
    冒泡排序
    时间复杂度：O(n²)
    空间复杂度：O(1)
    稳定排序
    """
    n = len(arr)
    for i in range(n):
        # 标记本轮是否有交换
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        # 如果本轮没有交换，说明数组已经有序
        if not swapped:
            break
    return arr
```

### 2. 选择排序

选择排序是一种简单的排序算法，它首先在未排序序列中找到最小元素，存放到排序序列的起始位置，然后，再从剩余未排序元素中继续寻找最小元素，然后放到已排序序列的末尾。

```python
def selection_sort(arr):
    """
    选择排序
    时间复杂度：O(n²)
    空间复杂度：O(1)
    不稳定排序
    """
    n = len(arr)
    for i in range(n):
        # 找到剩余未排序元素中的最小值
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        # 将最小值与当前位置交换
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr
```

### 3. 插入排序

插入排序是一种简单的排序算法，它的工作原理是通过构建有序序列，对于未排序数据，在已排序序列中从后向前扫描，找到相应位置并插入。

```python
def insertion_sort(arr):
    """
    插入排序
    时间复杂度：O(n²)
    空间复杂度：O(1)
    稳定排序
    """
    n = len(arr)
    for i in range(1, n):
        key = arr[i]
        j = i - 1
        # 将大于key的元素向右移动
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1
        # 插入key到正确位置
        arr[j + 1] = key
    return arr
```

### 4. 快速排序

快速排序是一种分治算法，它通过选择一个基准元素，将数组分为两部分，小于基准的元素放在左边，大于基准的元素放在右边，然后递归地对两部分进行排序。

```python
def quick_sort(arr):
    """
    快速排序
    时间复杂度：平均O(n log n)，最坏O(n²)
    空间复杂度：O(log n)
    不稳定排序
    """
    if len(arr) <= 1:
        return arr
    # 选择基准元素
    pivot = arr[len(arr) // 2]
    # 分区
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    # 递归排序
    return quick_sort(left) + middle + quick_sort(right)

# 原地快速排序（更节省空间）
def quick_sort_in_place(arr, low=0, high=None):
    """
    原地快速排序
    时间复杂度：平均O(n log n)，最坏O(n²)
    空间复杂度：O(log n)
    不稳定排序
    """
    if high is None:
        high = len(arr) - 1
    if low < high:
        # 分区
        pivot_index = partition(arr, low, high)
        # 递归排序左右两部分
        quick_sort_in_place(arr, low, pivot_index - 1)
        quick_sort_in_place(arr, pivot_index + 1, high)
    return arr

def partition(arr, low, high):
    """
    分区函数
    """
    # 选择最右边的元素作为基准
    pivot = arr[high]
    i = low - 1
    for j in range(low, high):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1
```

### 5. 归并排序

归并排序是一种分治算法，它将数组分成两半，分别对两半进行排序，然后将排序好的两半合并成一个有序数组。

```python
def merge_sort(arr):
    """
    归并排序
    时间复杂度：O(n log n)
    空间复杂度：O(n)
    稳定排序
    """
    if len(arr) <= 1:
        return arr
    # 分治
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    # 合并
    return merge(left, right)

def merge(left, right):
    """
    合并两个有序数组
    """
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    # 处理剩余元素
    result.extend(left[i:])
    result.extend(right[j:])
    return result
```

### 6. 堆排序

堆排序是一种基于比较的排序算法，它利用堆这种数据结构来进行排序。

```python
def heap_sort(arr):
    """
    堆排序
    时间复杂度：O(n log n)
    空间复杂度：O(1)
    不稳定排序
    """
    n = len(arr)
    # 构建最大堆
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i)
    # 逐个提取元素
    for i in range(n - 1, 0, -1):
        arr[i], arr[0] = arr[0], arr[i]  # 交换
        heapify(arr, i, 0)  # 对剩余堆进行调整
    return arr

def heapify(arr, n, i):
    """
    调整堆
    """
    largest = i  # 初始化largest为根
    left = 2 * i + 1  # 左子节点
    right = 2 * i + 2  # 右子节点
    # 如果左子节点大于根
    if left < n and arr[left] > arr[largest]:
        largest = left
    # 如果右子节点大于当前最大值
    if right < n and arr[right] > arr[largest]:
        largest = right
    # 如果最大值不是根
    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]  # 交换
        # 递归地调整受影响的子堆
        heapify(arr, n, largest)
```

## 排序算法的比较

| 排序算法 | 平均时间复杂度 | 最坏时间复杂度 | 空间复杂度 | 稳定性 | 适用场景 |
|---------|--------------|--------------|-----------|--------|----------|
| 冒泡排序 | O(n²) | O(n²) | O(1) | 稳定 | 小数据集 |
| 选择排序 | O(n²) | O(n²) | O(1) | 不稳定 | 小数据集 |
| 插入排序 | O(n²) | O(n²) | O(1) | 稳定 | 基本有序的数据集 |
| 快速排序 | O(n log n) | O(n²) | O(log n) | 不稳定 | 大多数场景 |
| 归并排序 | O(n log n) | O(n log n) | O(n) | 稳定 | 需要稳定排序的场景 |
| 堆排序 | O(n log n) | O(n log n) | O(1) | 不稳定 | 需要原地排序的场景 |

## 排序算法的工程应用

### 应用场景

1. **数据库排序**：对查询结果进行排序
2. **搜索引擎**：对搜索结果进行排序
3. **数据分析**：对数据进行排序以发现规律
4. **内存管理**：对内存块进行排序
5. **文件系统**：对文件列表进行排序

### 实际应用示例

#### 示例1：Top K问题

```python
def find_k_largest(nums, k):
    """
    找出数组中最大的k个元素
    使用堆排序的思想
    
    时间复杂度：O(n log k)
    空间复杂度：O(k)
    """
    import heapq
    # 使用最小堆，维护k个最大元素
    min_heap = []
    for num in nums:
        if len(min_heap) < k:
            heapq.heappush(min_heap, num)
        elif num > min_heap[0]:
            heapq.heappop(min_heap)
            heapq.heappush(min_heap, num)
    return min_heap
```

#### 示例2：排序链表

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def sort_list(head):
    """
    排序链表
    使用归并排序的思想
    
    时间复杂度：O(n log n)
    空间复杂度：O(log n)（递归调用栈）
    """
    if not head or not head.next:
        return head
    # 找到链表中点
    slow, fast = head, head.next
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    # 分割链表
    mid = slow.next
    slow.next = None
    # 递归排序左右两部分
    left = sort_list(head)
    right = sort_list(mid)
    # 合并排序后的链表
    return merge_linked_lists(left, right)

def merge_linked_lists(l1, l2):
    """
    合并两个有序链表
    """
    dummy = ListNode()
    current = dummy
    while l1 and l2:
        if l1.val < l2.val:
            current.next = l1
            l1 = l1.next
        else:
            current.next = l2
            l2 = l2.next
        current = current.next
    current.next = l1 or l2
    return dummy.next
```

## 常见错误与误区

1. **选择错误的排序算法**：在不适合的场景中使用了不合适的排序算法
2. **忽略稳定性**：在需要保持相等元素相对顺序的场景中使用了不稳定排序
3. **空间使用不当**：在内存受限的环境中使用了需要大量额外空间的排序算法
4. **时间复杂度理解错误**：错误理解排序算法的时间复杂度
5. **实现错误**：在实现排序算法时出现逻辑错误

## 架构师视角

作为架构师，你需要：

1. **选择合适的排序算法**：根据数据规模、数据特性和系统要求选择合适的排序算法
2. **考虑稳定性**：在需要保持相等元素相对顺序的场景中选择稳定排序
3. **考虑空间限制**：在内存受限的环境中选择原地排序算法
4. **优化排序性能**：根据具体场景优化排序算法的性能
5. **理解排序在系统中的应用**：如在数据库、搜索引擎等系统中的使用

## 面试可能的问题

1. 解释各种排序算法的原理
2. 比较不同排序算法的时间复杂度和空间复杂度
3. 什么是稳定排序？哪些排序算法是稳定的？
4. 如何选择合适的排序算法？
5. 排序算法在系统设计中的应用场景
6. 如何优化排序算法的性能？

## 延伸学习建议

1. 学习桶排序、计数排序、基数排序等非比较排序算法
2. 研究排序算法在并行计算中的应用
3. 学习外部排序算法
4. 了解排序算法在分布式系统中的应用
5. 实践实现各种排序算法并比较其性能

# 示例运行

if __name__ == "__main__":
    # 测试排序算法
    test_arr = [64, 34, 25, 12, 22, 11, 90]
    print(f"原始数组: {test_arr}")
    
    # 测试冒泡排序
    bubble_sorted = bubble_sort(test_arr.copy())
    print(f"冒泡排序: {bubble_sorted}")
    
    # 测试选择排序
    selection_sorted = selection_sort(test_arr.copy())
    print(f"选择排序: {selection_sorted}")
    
    # 测试插入排序
    insertion_sorted = insertion_sort(test_arr.copy())
    print(f"插入排序: {insertion_sorted}")
    
    # 测试快速排序
    quick_sorted = quick_sort(test_arr.copy())
    print(f"快速排序: {quick_sorted}")
    
    # 测试原地快速排序
    quick_in_place_sorted = quick_sort_in_place(test_arr.copy())
    print(f"原地快速排序: {quick_in_place_sorted}")
    
    # 测试归并排序
    merge_sorted = merge_sort(test_arr.copy())
    print(f"归并排序: {merge_sorted}")
    
    # 测试堆排序
    heap_sorted = heap_sort(test_arr.copy())
    print(f"堆排序: {heap_sorted}")
    
    # 测试Top K问题
    print("\n测试Top K问题:")
    nums = [3, 1, 6, 5, 2, 4, 8, 7]
    k = 3
    result = find_k_largest(nums, k)
    print(f"输入数组: {nums}")
    print(f"最大的{k}个元素: {sorted(result, reverse=True)}")
    
    # 测试排序链表
    print("\n测试排序链表:")
    # 构建链表: 4->2->1->3
    head = ListNode(4)
    head.next = ListNode(2)
    head.next.next = ListNode(1)
    head.next.next.next = ListNode(3)
    
    sorted_head = sort_list(head)
    print("排序后链表:")
    current = sorted_head
    while current:
        print(current.val, end="->")
        current = current.next
    print("None")