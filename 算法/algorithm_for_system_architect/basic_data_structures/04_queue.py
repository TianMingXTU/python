"""
文件名: 04_queue.py
主题: 队列

学习目标:
1. 理解队列的基本概念和特性
2. 掌握队列的基本操作
3. 理解队列在系统设计中的应用
4. 掌握队列和双端队列的实现方法

核心概念详解:
- 队列：一种先进先出(FIFO)的线性数据结构
- 入队：将元素添加到队列尾部
- 出队：从队列头部移除元素
- 队头：队列中最早添加的元素
- 队尾：队列中最新添加的元素

相关概念:
- 队列的容量：队列可以存储的元素数量
- 队列的长度：队列当前存储的元素数量
- 循环队列：使用固定大小数组实现的队列，通过取模操作实现循环
- 双端队列：允许在两端进行插入和删除操作的队列

复杂度分析:
- 入队：O(1)
- 出队：O(1)
- 查看队头：O(1)
- 搜索：O(n)

工程意义:
- 队列在任务调度、消息传递、缓冲区管理等场景中广泛应用
- 队列是许多算法和数据结构的基础，如广度优先搜索
- 队列在操作系统和分布式系统中起着重要作用

架构关联:
- 队列在消息队列系统中用于异步处理任务
- 队列在负载均衡中用于请求排队
- 架构师需要理解队列的工作原理以设计高性能系统

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中，Python的deque可以作为队列使用
"""

# 队列

## 什么是队列？

队列是一种线性数据结构，它遵循先进先出（First-In-First-Out, FIFO）的原则。队列的特点是：

1. **先进先出**：最早添加的元素最先被移除
2. **操作受限**：只能在队尾插入元素，在队头移除元素
3. **线性结构**：元素之间存在线性关系

## 队列的基本操作

### 入队（Enqueue）

将元素添加到队列尾部，时间复杂度为O(1)。

### 出队（Dequeue）

从队列头部移除元素并返回，时间复杂度为O(1)。

### 查看队头（Peek）

返回队头元素但不移除，时间复杂度为O(1)。

### 判空（Is Empty）

检查队列是否为空，时间复杂度为O(1)。

### 获取大小（Size）

返回队列中元素的数量，时间复杂度为O(1)。

## 队列的实现

### 使用数组实现

```python
class Queue:
    def __init__(self, capacity=None):
        """
        初始化队列
        capacity: 队列的容量，None表示无限制
        """
        self.queue = []
        self.capacity = capacity
    
    def enqueue(self, item):
        """
        入队操作
        时间复杂度：O(1)
        """
        if self.capacity is not None and len(self.queue) >= self.capacity:
            raise Exception("Queue overflow")
        self.queue.append(item)
    
    def dequeue(self):
        """
        出队操作
        时间复杂度：O(n) - 因为需要移动所有元素
        """
        if self.is_empty():
            raise Exception("Queue underflow")
        return self.queue.pop(0)
    
    def peek(self):
        """
        查看队头元素
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Queue is empty")
        return self.queue[0]
    
    def is_empty(self):
        """
        检查队列是否为空
        时间复杂度：O(1)
        """
        return len(self.queue) == 0
    
    def size(self):
        """
        返回队列的大小
        时间复杂度：O(1)
        """
        return len(self.queue)
    
    def __str__(self):
        """
        返回队列的字符串表示
        """
        return str(self.queue)
```

### 使用循环数组实现

```python
class CircularQueue:
    def __init__(self, capacity):
        """
        初始化循环队列
        capacity: 队列的容量
        """
        self.capacity = capacity
        self.queue = [None] * capacity
        self.front = 0  # 队头指针
        self.rear = 0   # 队尾指针
        self.size = 0   # 当前元素数量
    
    def enqueue(self, item):
        """
        入队操作
        时间复杂度：O(1)
        """
        if self.is_full():
            raise Exception("Queue overflow")
        self.queue[self.rear] = item
        self.rear = (self.rear + 1) % self.capacity
        self.size += 1
    
    def dequeue(self):
        """
        出队操作
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Queue underflow")
        value = self.queue[self.front]
        self.queue[self.front] = None
        self.front = (self.front + 1) % self.capacity
        self.size -= 1
        return value
    
    def peek(self):
        """
        查看队头元素
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Queue is empty")
        return self.queue[self.front]
    
    def is_empty(self):
        """
        检查队列是否为空
        时间复杂度：O(1)
        """
        return self.size == 0
    
    def is_full(self):
        """
        检查队列是否已满
        时间复杂度：O(1)
        """
        return self.size == self.capacity
    
    def size(self):
        """
        返回队列的大小
        时间复杂度：O(1)
        """
        return self.size
    
    def __str__(self):
        """
        返回队列的字符串表示
        """
        if self.is_empty():
            return "Empty"
        result = []
        index = self.front
        for _ in range(self.size):
            result.append(str(self.queue[index]))
            index = (index + 1) % self.capacity
        return "->".join(result)
```

### 使用链表实现

```python
class Node:
    def __init__(self, val=0, next=None):
        """
        链表节点
        """
        self.val = val
        self.next = next

class LinkedQueue:
    def __init__(self):
        """
        初始化链表队列
        """
        self.front = None  # 队头指针
        self.rear = None   # 队尾指针
        self.size = 0
    
    def enqueue(self, item):
        """
        入队操作
        时间复杂度：O(1)
        """
        new_node = Node(item)
        if self.is_empty():
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        self.size += 1
    
    def dequeue(self):
        """
        出队操作
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Queue underflow")
        value = self.front.val
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return value
    
    def peek(self):
        """
        查看队头元素
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Queue is empty")
        return self.front.val
    
    def is_empty(self):
        """
        检查队列是否为空
        时间复杂度：O(1)
        """
        return self.front is None
    
    def size(self):
        """
        返回队列的大小
        时间复杂度：O(1)
        """
        return self.size
    
    def __str__(self):
        """
        返回队列的字符串表示
        """
        if self.is_empty():
            return "Empty"
        result = []
        current = self.front
        while current:
            result.append(str(current.val))
            current = current.next
        return "->".join(result)
```

## 双端队列

双端队列（Deque）是一种允许在两端进行插入和删除操作的队列。

### 双端队列的实现

```python
class Deque:
    def __init__(self, capacity=None):
        """
        初始化双端队列
        capacity: 队列的容量，None表示无限制
        """
        self.deque = []
        self.capacity = capacity
    
    def add_front(self, item):
        """
        在队头添加元素
        时间复杂度：O(n) - 因为需要移动所有元素
        """
        if self.capacity is not None and len(self.deque) >= self.capacity:
            raise Exception("Deque overflow")
        self.deque.insert(0, item)
    
    def add_rear(self, item):
        """
        在队尾添加元素
        时间复杂度：O(1)
        """
        if self.capacity is not None and len(self.deque) >= self.capacity:
            raise Exception("Deque overflow")
        self.deque.append(item)
    
    def remove_front(self):
        """
        从队头移除元素
        时间复杂度：O(n) - 因为需要移动所有元素
        """
        if self.is_empty():
            raise Exception("Deque underflow")
        return self.deque.pop(0)
    
    def remove_rear(self):
        """
        从队尾移除元素
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Deque underflow")
        return self.deque.pop()
    
    def peek_front(self):
        """
        查看队头元素
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Deque is empty")
        return self.deque[0]
    
    def peek_rear(self):
        """
        查看队尾元素
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Deque is empty")
        return self.deque[-1]
    
    def is_empty(self):
        """
        检查队列是否为空
        时间复杂度：O(1)
        """
        return len(self.deque) == 0
    
    def size(self):
        """
        返回队列的大小
        时间复杂度：O(1)
        """
        return len(self.deque)
    
    def __str__(self):
        """
        返回队列的字符串表示
        """
        return str(self.deque)
```

## 队列的工程应用

### 应用场景

1. **任务调度**：操作系统中的进程调度
2. **消息队列**：异步处理任务
3. **缓冲区管理**：I/O操作的缓冲区
4. **广度优先搜索**：遍历图或树的算法
5. **负载均衡**：请求排队处理
6. **事件处理**：事件队列

### 实际应用示例

#### 示例1：广度优先搜索

```python
def bfs(graph, start):
    """
    使用队列实现广度优先搜索
    时间复杂度：O(V + E)
    空间复杂度：O(V)
    """
    visited = set()
    queue = []
    result = []
    
    queue.append(start)
    visited.add(start)
    
    while queue:
        node = queue.pop(0)
        result.append(node)
        
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    
    return result
```

#### 示例2：滑动窗口最大值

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

## 队列与其他数据结构的对比

| 数据结构 | 操作特点 | 应用场景 |
|---------|---------|----------|
| 队列 | 先进先出 | 任务调度、消息队列、广度优先搜索 |
| 栈 | 后进先出 | 函数调用、表达式求值、括号匹配 |
| 数组 | 随机访问 | 需要快速访问元素的场景 |
| 链表 | 灵活插入删除 | 需要频繁插入删除的场景 |

## 常见错误与误区

1. **队列溢出**：在固定容量的队列中添加过多元素
2. **队列下溢**：在空队列上执行出队操作
3. **内存泄漏**：在使用链表实现队列时，删除节点后没有释放内存
4. **错误的操作顺序**：在需要先进先出的场景中使用了后进先出的数据结构
5. **队列的滥用**：在不适合的场景中使用队列

## 架构师视角

作为架构师，你需要：

1. **选择合适的队列实现**：根据具体场景选择数组、循环数组或链表实现
2. **考虑队列的容量**：在资源受限的环境中，合理设置队列的容量
3. **优化队列的使用**：避免队列溢出和队列下溢的情况
4. **理解队列在系统中的应用**：如消息队列、任务调度等
5. **设计基于队列的系统**：如消息队列系统、负载均衡系统等

## 面试可能的问题

1. 解释队列的特性和优缺点
2. 队列的实现方法有哪些？
3. 如何使用队列实现广度优先搜索？
4. 循环队列的实现原理是什么？
5. 队列在系统设计中的应用场景

## 延伸学习建议

1. 学习消息队列系统的设计与实现
2. 研究队列在分布式系统中的应用
3. 学习基于队列的算法，如广度优先搜索
4. 了解队列在并发环境中的使用
5. 实践实现队列的各种变体，如优先级队列、延迟队列等

# 示例运行

if __name__ == "__main__":
    # 测试数组实现的队列
    print("测试数组实现的队列:")
    queue = Queue()
    queue.enqueue(1)
    queue.enqueue(2)
    queue.enqueue(3)
    print(f"入队后: {queue}")
    print(f"队头元素: {queue.peek()}")
    print(f"出队元素: {queue.dequeue()}")
    print(f"出队后: {queue}")
    print(f"队列是否为空: {queue.is_empty()}")
    print(f"队列的大小: {queue.size()}")
    
    # 测试循环队列
    print("\n测试循环队列:")
    circular_queue = CircularQueue(5)
    circular_queue.enqueue(1)
    circular_queue.enqueue(2)
    circular_queue.enqueue(3)
    circular_queue.enqueue(4)
    circular_queue.enqueue(5)
    print(f"入队后: {circular_queue}")
    print(f"队头元素: {circular_queue.peek()}")
    print(f"出队元素: {circular_queue.dequeue()}")
    print(f"出队后: {circular_queue}")
    circular_queue.enqueue(6)
    print(f"入队6后: {circular_queue}")
    print(f"队列是否已满: {circular_queue.is_full()}")
    print(f"队列的大小: {circular_queue.size()}")
    
    # 测试链表实现的队列
    print("\n测试链表实现的队列:")
    linked_queue = LinkedQueue()
    linked_queue.enqueue(1)
    linked_queue.enqueue(2)
    linked_queue.enqueue(3)
    print(f"入队后: {linked_queue}")
    print(f"队头元素: {linked_queue.peek()}")
    print(f"出队元素: {linked_queue.dequeue()}")
    print(f"出队后: {linked_queue}")
    print(f"队列是否为空: {linked_queue.is_empty()}")
    print(f"队列的大小: {linked_queue.size()}")
    
    # 测试双端队列
    print("\n测试双端队列:")
    deque = Deque()
    deque.add_rear(1)
    deque.add_rear(2)
    deque.add_front(0)
    print(f"添加元素后: {deque}")
    print(f"队头元素: {deque.peek_front()}")
    print(f"队尾元素: {deque.peek_rear()}")
    print(f"移除队头元素: {deque.remove_front()}")
    print(f"移除队尾元素: {deque.remove_rear()}")
    print(f"操作后: {deque}")
    print(f"队列是否为空: {deque.is_empty()}")
    print(f"队列的大小: {deque.size()}")
    
    # 测试广度优先搜索
    print("\n测试广度优先搜索:")
    graph = {
        'A': ['B', 'C'],
        'B': ['D', 'E'],
        'C': ['F'],
        'D': [],
        'E': ['F'],
        'F': []
    }
    print(f"图: {graph}")
    print(f"BFS遍历结果: {bfs(graph, 'A')}")
    
    # 测试滑动窗口最大值
    print("\n测试滑动窗口最大值:")
    nums = [1, 3, -1, -3, 5, 3, 6, 7]
    k = 3
    result = max_sliding_window(nums, k)
    print(f"输入: {nums}, k={k}")
    print(f"输出: {result}")