"""
文件名: 06_priority_queue_demo.py
主题: 优先级队列演示系统

学习目标:
1. 理解优先级队列的工作原理
2. 理解优先级队列的实现方式
3. 理解优先级队列在实际应用中的使用场景

核心概念详解:
- 优先级队列: 一种特殊的队列，其中每个元素都有一个优先级，优先级高的元素先被处理
- 堆: 一种完全二叉树，用于实现优先级队列，分为最大堆和最小堆
- 最大堆: 父节点的值大于或等于子节点的值
- 最小堆: 父节点的值小于或等于子节点的值
- 堆化: 将一个无序数组转换为堆的过程

相关概念:
- 二叉树: 每个节点最多有两个子节点的树结构
- 完全二叉树: 除了最后一层，其他层的节点都被完全填满，最后一层的节点从左到右填充
- 堆排序: 利用堆结构进行排序的算法
- 优先队列: 同优先级队列，是优先级队列的另一种称呼

复杂度分析:
- 时间复杂度: 
  - 插入元素: O(log n)
  - 删除最大/最小元素: O(log n)
  - 获取最大/最小元素: O(1)
- 空间复杂度: O(n)
- 最坏情况: O(log n)
- 平均情况: O(log n)

工程意义:
- 在任务调度系统中用于优先处理高优先级任务
- 在事件处理系统中用于处理不同优先级的事件
- 在网络协议中用于处理不同优先级的数据包
- 在操作系统中用于进程调度

架构关联:
- 它如何影响系统性能: 高效的优先级队列可以提高系统的响应速度和资源利用率
- 它如何影响扩展性: 优先级队列的实现需要考虑并发安全和分布式场景
- 它如何影响稳定性: 合理的优先级设置可以确保关键任务优先执行，提高系统稳定性

注意:
- 这是教学实现，接近工业级实现的核心逻辑
- 与真实工业实现的差异: 工业级实现会考虑并发安全、持久化等因素
"""

import heapq
import threading
import time
from datetime import datetime

class MaxHeapPriorityQueue:
    """最大堆优先级队列"""
    def __init__(self):
        """
        初始化最大堆优先级队列
        """
        self.heap = []
        self.lock = threading.RLock()
    
    def push(self, priority, item):
        """
        添加元素到优先级队列
        
        Args:
            priority: 优先级，值越大优先级越高
            item: 要添加的元素
        """
        with self.lock:
            # 使用负优先级来实现最大堆（因为heapq默认是最小堆）
            heapq.heappush(self.heap, (-priority, time.time(), item))
    
    def pop(self):
        """
        移除并返回优先级最高的元素
        
        Returns:
            tuple: (优先级, 元素)，如果队列为空返回None
        """
        with self.lock:
            if not self.heap:
                return None
            neg_priority, _, item = heapq.heappop(self.heap)
            return (-neg_priority, item)
    
    def peek(self):
        """
        返回优先级最高的元素，但不移除
        
        Returns:
            tuple: (优先级, 元素)，如果队列为空返回None
        """
        with self.lock:
            if not self.heap:
                return None
            neg_priority, _, item = self.heap[0]
            return (-neg_priority, item)
    
    def size(self):
        """
        获取队列大小
        
        Returns:
            int: 队列大小
        """
        with self.lock:
            return len(self.heap)
    
    def is_empty(self):
        """
        检查队列是否为空
        
        Returns:
            bool: 如果队列为空返回True，否则返回False
        """
        return self.size() == 0

class MinHeapPriorityQueue:
    """最小堆优先级队列"""
    def __init__(self):
        """
        初始化最小堆优先级队列
        """
        self.heap = []
        self.lock = threading.RLock()
    
    def push(self, priority, item):
        """
        添加元素到优先级队列
        
        Args:
            priority: 优先级，值越小优先级越高
            item: 要添加的元素
        """
        with self.lock:
            heapq.heappush(self.heap, (priority, time.time(), item))
    
    def pop(self):
        """
        移除并返回优先级最高的元素
        
        Returns:
            tuple: (优先级, 元素)，如果队列为空返回None
        """
        with self.lock:
            if not self.heap:
                return None
            priority, _, item = heapq.heappop(self.heap)
            return (priority, item)
    
    def peek(self):
        """
        返回优先级最高的元素，但不移除
        
        Returns:
            tuple: (优先级, 元素)，如果队列为空返回None
        """
        with self.lock:
            if not self.heap:
                return None
            priority, _, item = self.heap[0]
            return (priority, item)
    
    def size(self):
        """
        获取队列大小
        
        Returns:
            int: 队列大小
        """
        with self.lock:
            return len(self.heap)
    
    def is_empty(self):
        """
        检查队列是否为空
        
        Returns:
            bool: 如果队列为空返回True，否则返回False
        """
        return self.size() == 0

# 错误示例：使用列表实现的优先级队列
class BadPriorityQueue:
    """使用列表实现的优先级队列（错误示例）"""
    def __init__(self):
        self.items = []
    
    def push(self, priority, item):
        self.items.append((priority, item))
    
    def pop(self):
        if not self.items:
            return None
        # 每次都遍历整个列表寻找最高优先级的元素，时间复杂度O(n)
        max_priority = -float('inf')
        max_index = -1
        for i, (priority, item) in enumerate(self.items):
            if priority > max_priority:
                max_priority = priority
                max_index = i
        if max_index != -1:
            return self.items.pop(max_index)
        return None

# 示例：任务调度系统
class TaskScheduler:
    """基于优先级队列的任务调度系统"""
    def __init__(self):
        """
        初始化任务调度系统
        """
        self.queue = MaxHeapPriorityQueue()
        self.is_running = False
        self.thread = None
    
    def add_task(self, priority, task_name, duration=1):
        """
        添加任务到调度系统
        
        Args:
            priority: 任务优先级
            task_name: 任务名称
            duration: 任务执行时间（秒）
        """
        def task_func():
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始执行任务: {task_name} (优先级: {priority})")
            time.sleep(duration)
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 任务完成: {task_name}")
        
        self.queue.push(priority, task_func)
    
    def run(self):
        """
        运行调度系统
        """
        self.is_running = True
        while self.is_running and not self.queue.is_empty():
            _, task_func = self.queue.pop()
            task_func()
    
    def stop(self):
        """
        停止调度系统
        """
        self.is_running = False

# 示例：事件处理系统
class EventHandler:
    """基于优先级队列的事件处理系统"""
    def __init__(self):
        """
        初始化事件处理系统
        """
        self.queue = MinHeapPriorityQueue()  # 使用最小堆，优先级值越小优先级越高
    
    def add_event(self, priority, event_name, data=None):
        """
        添加事件到处理系统
        
        Args:
            priority: 事件优先级，值越小优先级越高
            event_name: 事件名称
            data: 事件数据
        """
        def event_handler():
            print(f"处理事件: {event_name} (优先级: {priority})")
            if data:
                print(f"事件数据: {data}")
        
        self.queue.push(priority, event_handler)
    
    def process_events(self):
        """
        处理所有事件
        """
        while not self.queue.is_empty():
            _, event_handler = self.queue.pop()
            event_handler()

# 性能测试函数
def performance_test():
    """性能测试"""
    print("=== 性能测试 ===")
    
    # 测试最大堆优先级队列
    max_heap = MaxHeapPriorityQueue()
    start_time = time.time()
    
    # 添加10000个元素
    for i in range(10000):
        max_heap.push(i % 100, f"item_{i}")
    add_time = time.time() - start_time
    print(f"添加10000个元素到最大堆耗时: {add_time:.4f} 秒")
    
    # 移除所有元素
    start_time = time.time()
    while not max_heap.is_empty():
        max_heap.pop()
    pop_time = time.time() - start_time
    print(f"从最大堆移除10000个元素耗时: {pop_time:.4f} 秒")
    
    # 测试最小堆优先级队列
    min_heap = MinHeapPriorityQueue()
    start_time = time.time()
    
    # 添加10000个元素
    for i in range(10000):
        min_heap.push(i % 100, f"item_{i}")
    add_time = time.time() - start_time
    print(f"添加10000个元素到最小堆耗时: {add_time:.4f} 秒")
    
    # 移除所有元素
    start_time = time.time()
    while not min_heap.is_empty():
        min_heap.pop()
    pop_time = time.time() - start_time
    print(f"从最小堆移除10000个元素耗时: {pop_time:.4f} 秒")
    
    # 测试错误示例
    bad_queue = BadPriorityQueue()
    start_time = time.time()
    
    # 添加1000个元素
    for i in range(1000):
        bad_queue.push(i % 100, f"item_{i}")
    add_time = time.time() - start_time
    print(f"添加1000个元素到列表实现的队列耗时: {add_time:.4f} 秒")
    
    # 移除所有元素
    start_time = time.time()
    while True:
        item = bad_queue.pop()
        if item is None:
            break
    pop_time = time.time() - start_time
    print(f"从列表实现的队列移除1000个元素耗时: {pop_time:.4f} 秒")
    
    print("=== 性能测试完成 ===")

# 并发测试函数
def concurrency_test():
    """
    并发测试
    """
    print("\n=== 并发测试 ===")
    
    queue = MaxHeapPriorityQueue()
    count = 0
    lock = threading.Lock()
    
    def producer():
        for i in range(1000):
            queue.push(i % 10, f"item_{i}")
    
    def consumer():
        nonlocal count
        for i in range(1000):
            item = queue.pop()
            if item:
                with lock:
                    count += 1
    
    # 创建4个生产者线程和4个消费者线程
    threads = []
    for i in range(4):
        t = threading.Thread(target=producer)
        threads.append(t)
        t.start()
    
    for i in range(4):
        t = threading.Thread(target=consumer)
        threads.append(t)
        t.start()
    
    # 等待所有线程完成
    for t in threads:
        t.join()
    
    print(f"并发测试结果: 处理了 {count} 个元素")
    print("=== 并发测试完成 ===")

# 主函数
if __name__ == "__main__":
    print("=== 优先级队列演示系统 ===")
    
    # 示例1：最大堆优先级队列
    print("\n示例1：最大堆优先级队列")
    max_queue = MaxHeapPriorityQueue()
    
    # 添加元素
    max_queue.push(5, "低优先级任务")
    max_queue.push(10, "中优先级任务")
    max_queue.push(1, "最低优先级任务")
    max_queue.push(20, "高优先级任务")
    
    # 查看队列大小
    print(f"队列大小: {max_queue.size()}")
    
    # 查看最高优先级元素
    print(f"最高优先级元素: {max_queue.peek()}")
    
    # 移除元素
    while not max_queue.is_empty():
        priority, item = max_queue.pop()
        print(f"移除元素: 优先级={priority}, 内容={item}")
    
    # 示例2：最小堆优先级队列
    print("\n示例2：最小堆优先级队列")
    min_queue = MinHeapPriorityQueue()
    
    # 添加元素
    min_queue.push(5, "中优先级事件")
    min_queue.push(1, "高优先级事件")
    min_queue.push(10, "低优先级事件")
    min_queue.push(3, "较高优先级事件")
    
    # 查看队列大小
    print(f"队列大小: {min_queue.size()}")
    
    # 查看最高优先级元素
    print(f"最高优先级元素: {min_queue.peek()}")
    
    # 移除元素
    while not min_queue.is_empty():
        priority, item = min_queue.pop()
        print(f"移除元素: 优先级={priority}, 内容={item}")
    
    # 示例3：任务调度系统
    print("\n示例3：任务调度系统")
    scheduler = TaskScheduler()
    
    # 添加任务
    scheduler.add_task(1, "低优先级任务", 0.5)
    scheduler.add_task(5, "中优先级任务", 0.5)
    scheduler.add_task(10, "高优先级任务", 0.5)
    scheduler.add_task(3, "较低优先级任务", 0.5)
    
    # 运行调度系统
    scheduler.run()
    
    # 示例4：事件处理系统
    print("\n示例4：事件处理系统")
    event_handler = EventHandler()
    
    # 添加事件
    event_handler.add_event(3, "普通事件")
    event_handler.add_event(1, "紧急事件")
    event_handler.add_event(5, "低优先级事件")
    event_handler.add_event(2, "重要事件")
    
    # 处理事件
    event_handler.process_events()
    
    # 运行性能测试
    performance_test()
    
    # 运行并发测试
    concurrency_test()

# 架构视角总结:
"""
优先级队列是系统设计中的重要组件，它具有以下优势：

1. 高效性: 基于堆实现的优先级队列，插入和删除操作的时间复杂度都是O(log n)
2. 灵活性: 支持不同类型的优先级定义（最大堆或最小堆）
3. 可靠性: 确保高优先级的任务或事件能够优先处理
4. 可扩展性: 可以处理大量的任务或事件

在实际系统中，优先级队列的应用场景包括：
- 任务调度系统: 优先处理高优先级的任务
- 事件处理系统: 优先处理紧急事件
- 网络协议: 处理不同优先级的数据包
- 操作系统: 进程调度和资源分配
- 图算法: 如Dijkstra最短路径算法

架构师需要理解优先级队列的工作原理和实现方式，以便在系统设计中合理使用它来提高系统的性能和可靠性。同时，架构师还需要考虑优先级队列在并发环境和分布式系统中的实现和优化。
"""

# 面试问法:
"""
1. 什么是优先级队列？它的工作原理是什么？
2. 如何实现一个优先级队列？
3. 最大堆和最小堆的区别是什么？
4. 优先级队列在哪些场景中会被使用？
5. 如何在并发环境中实现一个线程安全的优先级队列？
6. 优先级队列与普通队列的区别是什么？
"""

# 延伸学习建议:
"""
1. 学习堆排序算法，了解堆的更多应用
2. 研究Java中的PriorityQueue实现
3. 了解分布式环境中的优先级队列实现
4. 学习优先级队列在图算法中的应用，如Dijkstra算法
5. 实现一个支持动态优先级调整的优先级队列
"""
