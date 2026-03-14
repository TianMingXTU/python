"""
文件名: 07_priority_queue.py
主题: 优先级队列（Priority Queue）

学习目标:
1. 理解优先级队列的概念和工作原理
2. 掌握优先级队列的实现方法
3. 理解优先级队列在系统设计中的应用

核心概念详解:
- 优先级队列：一种特殊的队列，元素按照优先级顺序出队
- 堆：实现优先级队列的常用数据结构，分为最大堆和最小堆
- 最大堆：父节点的值总是大于或等于子节点的值
- 最小堆：父节点的值总是小于或等于子节点的值
- 堆化：将一个无序数组转换为堆的过程

相关概念:
- 二叉树：堆是一种特殊的完全二叉树
- 优先队列：优先级队列的另一种称呼
- 优先级调度：基于优先级队列的调度算法
- 堆排序：利用堆进行排序的算法

复杂度分析:
- 时间复杂度：
  - 插入操作：O(log n)
  - 删除最大/最小元素：O(log n)
  - 查看最大/最小元素：O(1)
- 空间复杂度：O(n)
- 最坏情况：与平均情况相同，均为O(log n)

工程意义:
- 在操作系统中用于进程调度
- 在网络路由中用于数据包转发优先级
- 在任务管理系统中用于任务优先级排序
- 在图算法中用于最短路径计算

架构关联:
- 它如何影响系统性能：高效的优先级管理可以提高系统响应速度
- 它如何影响系统扩展性：可以根据优先级动态调整资源分配
- 它如何影响系统稳定性：合理的优先级设置可以防止低优先级任务饿死

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异：工业级实现可能会使用更复杂的数据结构，如斐波那契堆
"""

class MaxHeap:
    """
    最大堆实现
    
    特性:
    - 父节点的值总是大于或等于子节点的值
    - 完全二叉树结构
    - 使用数组存储
    """
    
    def __init__(self):
        """
        初始化最大堆
        """
        self.heap = []
    
    def _parent(self, index):
        """
        获取父节点索引
        
        参数:
        - index: 当前节点索引
        
        返回:
        - 父节点索引
        """
        return (index - 1) // 2
    
    def _left_child(self, index):
        """
        获取左子节点索引
        
        参数:
        - index: 当前节点索引
        
        返回:
        - 左子节点索引
        """
        return 2 * index + 1
    
    def _right_child(self, index):
        """
        获取右子节点索引
        
        参数:
        - index: 当前节点索引
        
        返回:
        - 右子节点索引
        """
        return 2 * index + 2
    
    def _swap(self, i, j):
        """
        交换两个节点的值
        
        参数:
        - i, j: 要交换的节点索引
        """
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
    
    def _sift_up(self, index):
        """
        向上调整堆
        
        参数:
        - index: 要调整的节点索引
        """
        parent = self._parent(index)
        # 如果当前节点大于父节点，则交换
        if index > 0 and self.heap[index] > self.heap[parent]:
            self._swap(index, parent)
            self._sift_up(parent)
    
    def _sift_down(self, index):
        """
        向下调整堆
        
        参数:
        - index: 要调整的节点索引
        """
        max_index = index
        left = self._left_child(index)
        right = self._right_child(index)
        
        # 比较左子节点
        if left < len(self.heap) and self.heap[left] > self.heap[max_index]:
            max_index = left
        
        # 比较右子节点
        if right < len(self.heap) and self.heap[right] > self.heap[max_index]:
            max_index = right
        
        # 如果最大值不是当前节点，则交换并继续调整
        if max_index != index:
            self._swap(index, max_index)
            self._sift_down(max_index)
    
    def insert(self, value):
        """
        插入元素到堆中
        
        参数:
        - value: 要插入的元素值
        """
        self.heap.append(value)
        self._sift_up(len(self.heap) - 1)
    
    def extract_max(self):
        """
        提取并返回堆中的最大值
        
        返回:
        - 堆中的最大值，如果堆为空返回None
        """
        if not self.heap:
            return None
        
        # 保存最大值
        max_value = self.heap[0]
        # 将最后一个元素移到堆顶
        last_value = self.heap.pop()
        
        if self.heap:
            self.heap[0] = last_value
            self._sift_down(0)
        
        return max_value
    
    def get_max(self):
        """
        获取堆中的最大值但不取出
        
        返回:
        - 堆中的最大值，如果堆为空返回None
        """
        return self.heap[0] if self.heap else None
    
    def size(self):
        """
        获取堆的大小
        
        返回:
        - 堆中元素的数量
        """
        return len(self.heap)
    
    def is_empty(self):
        """
        检查堆是否为空
        
        返回:
        - bool: 堆为空返回True，否则返回False
        """
        return len(self.heap) == 0


class MinHeap:
    """
    最小堆实现
    
    特性:
    - 父节点的值总是小于或等于子节点的值
    - 完全二叉树结构
    - 使用数组存储
    """
    
    def __init__(self):
        """
        初始化最小堆
        """
        self.heap = []
    
    def _parent(self, index):
        """
        获取父节点索引
        
        参数:
        - index: 当前节点索引
        
        返回:
        - 父节点索引
        """
        return (index - 1) // 2
    
    def _left_child(self, index):
        """
        获取左子节点索引
        
        参数:
        - index: 当前节点索引
        
        返回:
        - 左子节点索引
        """
        return 2 * index + 1
    
    def _right_child(self, index):
        """
        获取右子节点索引
        
        参数:
        - index: 当前节点索引
        
        返回:
        - 右子节点索引
        """
        return 2 * index + 2
    
    def _swap(self, i, j):
        """
        交换两个节点的值
        
        参数:
        - i, j: 要交换的节点索引
        """
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
    
    def _sift_up(self, index):
        """
        向上调整堆
        
        参数:
        - index: 要调整的节点索引
        """
        parent = self._parent(index)
        # 如果当前节点小于父节点，则交换
        if index > 0 and self.heap[index] < self.heap[parent]:
            self._swap(index, parent)
            self._sift_up(parent)
    
    def _sift_down(self, index):
        """
        向下调整堆
        
        参数:
        - index: 要调整的节点索引
        """
        min_index = index
        left = self._left_child(index)
        right = self._right_child(index)
        
        # 比较左子节点
        if left < len(self.heap) and self.heap[left] < self.heap[min_index]:
            min_index = left
        
        # 比较右子节点
        if right < len(self.heap) and self.heap[right] < self.heap[min_index]:
            min_index = right
        
        # 如果最小值不是当前节点，则交换并继续调整
        if min_index != index:
            self._swap(index, min_index)
            self._sift_down(min_index)
    
    def insert(self, value):
        """
        插入元素到堆中
        
        参数:
        - value: 要插入的元素值
        """
        self.heap.append(value)
        self._sift_up(len(self.heap) - 1)
    
    def extract_min(self):
        """
        提取并返回堆中的最小值
        
        返回:
        - 堆中的最小值，如果堆为空返回None
        """
        if not self.heap:
            return None
        
        # 保存最小值
        min_value = self.heap[0]
        # 将最后一个元素移到堆顶
        last_value = self.heap.pop()
        
        if self.heap:
            self.heap[0] = last_value
            self._sift_down(0)
        
        return min_value
    
    def get_min(self):
        """
        获取堆中的最小值但不取出
        
        返回:
        - 堆中的最小值，如果堆为空返回None
        """
        return self.heap[0] if self.heap else None
    
    def size(self):
        """
        获取堆的大小
        
        返回:
        - 堆中元素的数量
        """
        return len(self.heap)
    
    def is_empty(self):
        """
        检查堆是否为空
        
        返回:
        - bool: 堆为空返回True，否则返回False
        """
        return len(self.heap) == 0


class PriorityQueue:
    """
    优先级队列实现
    
    特性:
    - 基于最小堆实现
    - 支持自定义优先级
    - 支持任务对象
    """
    
    def __init__(self):
        """
        初始化优先级队列
        """
        self.heap = []
    
    def _parent(self, index):
        """
        获取父节点索引
        
        参数:
        - index: 当前节点索引
        
        返回:
        - 父节点索引
        """
        return (index - 1) // 2
    
    def _left_child(self, index):
        """
        获取左子节点索引
        
        参数:
        - index: 当前节点索引
        
        返回:
        - 左子节点索引
        """
        return 2 * index + 1
    
    def _right_child(self, index):
        """
        获取右子节点索引
        
        参数:
        - index: 当前节点索引
        
        返回:
        - 右子节点索引
        """
        return 2 * index + 2
    
    def _swap(self, i, j):
        """
        交换两个节点的值
        
        参数:
        - i, j: 要交换的节点索引
        """
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
    
    def _sift_up(self, index):
        """
        向上调整堆
        
        参数:
        - index: 要调整的节点索引
        """
        parent = self._parent(index)
        # 如果当前节点的优先级小于父节点，则交换
        if index > 0 and self.heap[index][0] < self.heap[parent][0]:
            self._swap(index, parent)
            self._sift_up(parent)
    
    def _sift_down(self, index):
        """
        向下调整堆
        
        参数:
        - index: 要调整的节点索引
        """
        min_index = index
        left = self._left_child(index)
        right = self._right_child(index)
        
        # 比较左子节点
        if left < len(self.heap) and self.heap[left][0] < self.heap[min_index][0]:
            min_index = left
        
        # 比较右子节点
        if right < len(self.heap) and self.heap[right][0] < self.heap[min_index][0]:
            min_index = right
        
        # 如果最小值不是当前节点，则交换并继续调整
        if min_index != index:
            self._swap(index, min_index)
            self._sift_down(min_index)
    
    def push(self, priority, item):
        """
        向优先级队列中添加元素
        
        参数:
        - priority: 元素的优先级，值越小优先级越高
        - item: 要添加的元素
        """
        self.heap.append((priority, item))
        self._sift_up(len(self.heap) - 1)
    
    def pop(self):
        """
        从优先级队列中取出优先级最高的元素
        
        返回:
        - 优先级最高的元素，如果队列为空返回None
        """
        if not self.heap:
            return None
        
        # 保存优先级最高的元素
        _, item = self.heap[0]
        # 将最后一个元素移到堆顶
        last = self.heap.pop()
        
        if self.heap:
            self.heap[0] = last
            self._sift_down(0)
        
        return item
    
    def peek(self):
        """
        查看优先级最高的元素但不取出
        
        返回:
        - 优先级最高的元素，如果队列为空返回None
        """
        return self.heap[0][1] if self.heap else None
    
    def size(self):
        """
        获取优先级队列的大小
        
        返回:
        - 队列中元素的数量
        """
        return len(self.heap)
    
    def is_empty(self):
        """
        检查优先级队列是否为空
        
        返回:
        - bool: 队列为空返回True，否则返回False
        """
        return len(self.heap) == 0


# 错误示例
class BuggyPriorityQueue:
    """
    有问题的优先级队列实现
    
    问题:
    1. 没有正确实现堆结构
    2. 插入和删除操作的时间复杂度为O(n)
    3. 没有维护堆的性质
    """
    
    def __init__(self):
        self.items = []
    
    def push(self, priority, item):
        # 错误：直接添加到列表末尾，没有维护堆结构
        self.items.append((priority, item))
    
    def pop(self):
        if not self.items:
            return None
        # 错误：线性搜索最小值，时间复杂度O(n)
        min_idx = 0
        for i in range(1, len(self.items)):
            if self.items[i][0] < self.items[min_idx][0]:
                min_idx = i
        _, item = self.items.pop(min_idx)
        return item


# 示例运行
if __name__ == "__main__":
    print("=== 最大堆示例 ===")
    max_heap = MaxHeap()
    
    # 测试插入
    print("测试插入操作:")
    for i in [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]:
        max_heap.insert(i)
        print(f"插入 {i} 后，堆顶元素: {max_heap.get_max()}")
    
    # 测试提取最大值
    print("\n测试提取最大值操作:")
    while not max_heap.is_empty():
        max_val = max_heap.extract_max()
        print(f"提取最大值: {max_val}")
    
    print("\n=== 最小堆示例 ===")
    min_heap = MinHeap()
    
    # 测试插入
    print("测试插入操作:")
    for i in [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]:
        min_heap.insert(i)
        print(f"插入 {i} 后，堆顶元素: {min_heap.get_min()}")
    
    # 测试提取最小值
    print("\n测试提取最小值操作:")
    while not min_heap.is_empty():
        min_val = min_heap.extract_min()
        print(f"提取最小值: {min_val}")
    
    print("\n=== 优先级队列示例 ===")
    pq = PriorityQueue()
    
    # 测试插入
    print("测试插入操作:")
    tasks = [
        (1, "紧急任务：服务器宕机"),
        (5, "常规任务：数据备份"),
        (3, "重要任务：修复bug"),
        (2, "高优先级任务：安全漏洞"),
        (4, "中等优先级任务：优化代码")
    ]
    
    for priority, task in tasks:
        pq.push(priority, task)
        print(f"插入任务 '{task}' (优先级: {priority})")
    
    # 测试提取
    print("\n测试提取操作:")
    while not pq.is_empty():
        task = pq.pop()
        print(f"执行任务: {task}")


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    
    # 测试不同大小的堆性能
    sizes = [1000, 10000, 100000]
    
    for size in sizes:
        print(f"\n测试大小为 {size} 的堆性能:")
        
        # 测试最大堆
        max_heap = MaxHeap()
        start_time = time.time()
        for i in range(size):
            max_heap.insert(i)
        insert_time = time.time() - start_time
        print(f"最大堆插入 {size} 个元素耗时: {insert_time:.4f} 秒")
        
        start_time = time.time()
        while not max_heap.is_empty():
            max_heap.extract_max()
        extract_time = time.time() - start_time
        print(f"最大堆提取 {size} 个元素耗时: {extract_time:.4f} 秒")
        
        # 测试最小堆
        min_heap = MinHeap()
        start_time = time.time()
        for i in range(size):
            min_heap.insert(i)
        insert_time = time.time() - start_time
        print(f"最小堆插入 {size} 个元素耗时: {insert_time:.4f} 秒")
        
        start_time = time.time()
        while not min_heap.is_empty():
            min_heap.extract_min()
        extract_time = time.time() - start_time
        print(f"最小堆提取 {size} 个元素耗时: {extract_time:.4f} 秒")


# 架构视角总结
"""
优先级队列在系统架构中的应用：

1. 操作系统进程调度：
   - 基于优先级的进程调度算法
   - 实时系统中的任务优先级管理

2. 网络系统：
   - 数据包转发优先级
   - 流量整形和拥塞控制

3. 任务管理系统：
   - 工作队列中的任务优先级排序
   - 延迟队列的实现

4. 图算法：
   - Dijkstra最短路径算法
   - Prim最小生成树算法

5. 事件驱动系统：
   - 事件优先级管理
   - 消息队列中的消息优先级

设计考虑因素：
- 优先级的定义：如何定义任务的优先级
- 优先级的更新：任务优先级变化时如何调整
- 公平性：如何防止低优先级任务饿死
- 性能：选择合适的堆实现以满足性能要求
- 线程安全：多线程环境下的并发访问
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是优先级队列？它的工作原理是什么？
2. 优先级队列和普通队列有什么区别？
3. 如何实现优先级队列？
4. 最大堆和最小堆有什么区别？
5. 优先级队列在系统设计中的应用场景有哪些？
6. 如何处理优先级相同的元素？
7. 如何实现一个支持优先级更新的优先级队列？
8. 优先级队列的时间复杂度是多少？
9. 为什么使用堆来实现优先级队列？
10. 如何实现一个线程安全的优先级队列？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习斐波那契堆的实现，它在某些操作上具有更好的时间复杂度
2. 了解Python标准库中的heapq模块
3. 研究优先级队列在分布式系统中的应用
4. 学习如何使用优先级队列实现调度算法
5. 探索优先级队列在实时系统中的应用
6. 了解优先级队列的内存优化策略
7. 学习如何处理优先级队列中的死锁问题
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
