"""
文件名: 06_ring_buffer.py
主题: 环形缓冲区（Ring Buffer）

学习目标:
1. 理解环形缓冲区的概念和工作原理
2. 掌握环形缓冲区的实现方法
3. 理解环形缓冲区在系统设计中的应用

核心概念详解:
- 环形缓冲区：一种固定大小的循环数据结构，使用单一、连续的缓冲区空间，按照FIFO原则管理数据
- 读写指针：用于追踪数据的写入位置和读取位置
- 满/空状态：当读指针追上写指针时缓冲区为空，当写指针追上读指针时缓冲区为满
- 边界条件：需要处理缓冲区满和缓冲区空的情况

相关概念:
- 队列：环形缓冲区是队列的一种特殊实现
- 固定大小缓冲区：与动态大小的数据结构相比，固定大小可以减少内存分配开销
- 无锁设计：环形缓冲区在某些场景下可以实现无锁操作，提高并发性能

复杂度分析:
- 时间复杂度：入队和出队操作均为O(1)
- 空间复杂度：O(n)，其中n是缓冲区大小
- 最坏情况：与平均情况相同，均为O(1)

工程意义:
- 在嵌入式系统中用于数据采集和处理
- 在网络协议栈中用于数据包缓存
- 在音频/视频处理中用于数据流缓冲
- 在多线程/多进程通信中作为安全的数据交换机制

架构关联:
- 它如何影响系统性能：固定大小的缓冲区可以减少内存分配开销，提高数据处理速度
- 它如何影响系统扩展性：可以根据需求调整缓冲区大小，适应不同的数据流量
- 它如何影响系统稳定性：通过限制缓冲区大小，可以防止内存过度使用

注意:
- 这是教学实现，工业实现可能会包含更多优化和安全检查
- 与真实工业实现的差异：工业级实现可能会使用原子操作、内存屏障等技术确保线程安全
"""

class RingBuffer:
    """
    环形缓冲区实现
    
    特性:
    - 固定大小的缓冲区
    - FIFO (先进先出) 数据结构
    - O(1) 时间复杂度的入队和出队操作
    - 支持线程安全（可选）
    """
    
    def __init__(self, capacity):
        """
        初始化环形缓冲区
        
        参数:
        - capacity: 缓冲区容量，必须大于0
        """
        if capacity <= 0:
            raise ValueError("缓冲区容量必须大于0")
        
        self.capacity = capacity
        self.buffer = [None] * capacity
        self.read_ptr = 0  # 读指针
        self.write_ptr = 0  # 写指针
        self.size = 0  # 当前缓冲区中的元素数量
    
    def is_empty(self):
        """
        检查缓冲区是否为空
        
        返回:
        - bool: 缓冲区为空返回True，否则返回False
        """
        return self.size == 0
    
    def is_full(self):
        """
        检查缓冲区是否已满
        
        返回:
        - bool: 缓冲区已满返回True，否则返回False
        """
        return self.size == self.capacity
    
    def enqueue(self, item):
        """
        向缓冲区添加元素
        
        参数:
        - item: 要添加的元素
        
        返回:
        - bool: 添加成功返回True，缓冲区已满返回False
        """
        if self.is_full():
            return False
        
        self.buffer[self.write_ptr] = item
        # 写指针循环移动
        self.write_ptr = (self.write_ptr + 1) % self.capacity
        self.size += 1
        return True
    
    def dequeue(self):
        """
        从缓冲区取出元素
        
        返回:
        - 取出的元素，如果缓冲区为空返回None
        """
        if self.is_empty():
            return None
        
        item = self.buffer[self.read_ptr]
        # 读指针循环移动
        self.read_ptr = (self.read_ptr + 1) % self.capacity
        self.size -= 1
        return item
    
    def peek(self):
        """
        查看缓冲区头部元素但不取出
        
        返回:
        - 缓冲区头部元素，如果缓冲区为空返回None
        """
        if self.is_empty():
            return None
        return self.buffer[self.read_ptr]
    
    def get_size(self):
        """
        获取当前缓冲区中的元素数量
        
        返回:
        - int: 当前元素数量
        """
        return self.size
    
    def get_capacity(self):
        """
        获取缓冲区容量
        
        返回:
        - int: 缓冲区容量
        """
        return self.capacity


class ThreadSafeRingBuffer(RingBuffer):
    """
    线程安全的环形缓冲区实现
    
    特性:
    - 继承自RingBuffer
    - 使用锁保证线程安全
    - 适用于多线程环境
    """
    
    def __init__(self, capacity):
        """
        初始化线程安全的环形缓冲区
        
        参数:
        - capacity: 缓冲区容量，必须大于0
        """
        super().__init__(capacity)
        import threading
        self.lock = threading.Lock()
    
    def enqueue(self, item):
        """
        线程安全的入队操作
        
        参数:
        - item: 要添加的元素
        
        返回:
        - bool: 添加成功返回True，缓冲区已满返回False
        """
        with self.lock:
            return super().enqueue(item)
    
    def dequeue(self):
        """
        线程安全的出队操作
        
        返回:
        - 取出的元素，如果缓冲区为空返回None
        """
        with self.lock:
            return super().dequeue()
    
    def peek(self):
        """
        线程安全的查看操作
        
        返回:
        - 缓冲区头部元素，如果缓冲区为空返回None
        """
        with self.lock:
            return super().peek()
    
    def is_empty(self):
        """
        线程安全的检查缓冲区是否为空
        
        返回:
        - bool: 缓冲区为空返回True，否则返回False
        """
        with self.lock:
            return super().is_empty()
    
    def is_full(self):
        """
        线程安全的检查缓冲区是否已满
        
        返回:
        - bool: 缓冲区已满返回True，否则返回False
        """
        with self.lock:
            return super().is_full()
    
    def get_size(self):
        """
        线程安全的获取当前元素数量
        
        返回:
        - int: 当前元素数量
        """
        with self.lock:
            return super().get_size()


# 错误示例
class BuggyRingBuffer:
    """
    有问题的环形缓冲区实现
    
    问题:
    1. 没有正确处理满/空状态
    2. 读写指针移动逻辑错误
    3. 缺少边界检查
    """
    
    def __init__(self, capacity):
        self.capacity = capacity
        self.buffer = [None] * capacity
        self.read_ptr = 0
        self.write_ptr = 0
    
    def enqueue(self, item):
        # 错误：没有检查缓冲区是否已满
        self.buffer[self.write_ptr] = item
        # 错误：指针移动没有取模
        self.write_ptr += 1
        return True
    
    def dequeue(self):
        # 错误：没有检查缓冲区是否为空
        item = self.buffer[self.read_ptr]
        # 错误：指针移动没有取模
        self.read_ptr += 1
        return item


# 示例运行
if __name__ == "__main__":
    print("=== 环形缓冲区示例 ===")
    
    # 创建一个容量为5的环形缓冲区
    rb = RingBuffer(5)
    
    # 测试入队
    print("测试入队操作:")
    for i in range(6):
        success = rb.enqueue(f"item_{i}")
        print(f"入队 item_{i}: {'成功' if success else '失败（缓冲区已满）'}")
    
    # 测试查看头部元素
    print(f"\n查看头部元素: {rb.peek()}")
    
    # 测试出队
    print("\n测试出队操作:")
    for i in range(6):
        item = rb.dequeue()
        print(f"出队: {item if item else '缓冲区为空'}")
    
    # 测试循环使用
    print("\n测试循环使用:")
    for i in range(8):
        success = rb.enqueue(f"new_item_{i}")
        print(f"入队 new_item_{i}: {'成功' if success else '失败（缓冲区已满）'}")
        if i >= 3:
            item = rb.dequeue()
            print(f"出队: {item}")
    
    # 测试线程安全版本
    print("\n=== 线程安全环形缓冲区示例 ===")
    import threading
    import time
    
    ts_rb = ThreadSafeRingBuffer(10)
    
    def producer():
        for i in range(15):
            success = ts_rb.enqueue(f"produced_{i}")
            print(f"生产者: 入队 produced_{i}: {'成功' if success else '失败（缓冲区已满）'}")
            time.sleep(0.1)
    
    def consumer():
        for i in range(15):
            item = ts_rb.dequeue()
            print(f"消费者: 出队: {item if item else '缓冲区为空'}")
            time.sleep(0.2)
    
    # 启动生产者和消费者线程
    t1 = threading.Thread(target=producer)
    t2 = threading.Thread(target=consumer)
    
    t1.start()
    t2.start()
    
    t1.join()
    t2.join()
    
    print(f"\n最终缓冲区大小: {ts_rb.get_size()}")


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    
    # 测试不同容量的环形缓冲区性能
    capacities = [1000, 10000, 100000]
    operations = 1000000
    
    for capacity in capacities:
        print(f"\n测试容量为 {capacity} 的环形缓冲区性能:")
        
        # 创建环形缓冲区
        rb = RingBuffer(capacity)
        
        # 测试入队操作
        start_time = time.time()
        for i in range(operations):
            rb.enqueue(i)
            if rb.is_full():
                rb.dequeue()
        enqueue_time = time.time() - start_time
        print(f"入队 {operations} 次耗时: {enqueue_time:.4f} 秒")
        
        # 清空缓冲区
        while not rb.is_empty():
            rb.dequeue()
        
        # 测试出队操作
        for i in range(capacity):
            rb.enqueue(i)
        
        start_time = time.time()
        for i in range(operations):
            rb.dequeue()
            rb.enqueue(i)
        dequeue_time = time.time() - start_time
        print(f"出队 {operations} 次耗时: {dequeue_time:.4f} 秒")


# 架构视角总结
"""
环形缓冲区在系统架构中的应用：

1. 数据采集系统：
   - 用于存储传感器数据，平衡数据产生和处理速度
   - 防止数据丢失，提供缓冲能力

2. 网络系统：
   - 在网络协议栈中用于数据包缓冲
   - 处理网络拥塞时的流量控制

3. 多媒体处理：
   - 音频/视频流的缓冲区
   - 解决播放和处理速度不匹配的问题

4. 多线程通信：
   - 作为线程间安全的数据交换机制
   - 减少线程间的直接依赖

5. 嵌入式系统：
   - 由于固定大小，适合内存受限的环境
   - 可预测的内存使用

设计考虑因素：
- 缓冲区大小：需要根据实际应用场景调整
- 线程安全：多线程环境需要考虑同步问题
- 边界条件：需要正确处理缓冲区满和空的情况
- 性能优化：在高并发场景下可能需要无锁设计
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是环形缓冲区？它的工作原理是什么？
2. 环形缓冲区与普通队列有什么区别？
3. 如何判断环形缓冲区是满还是空？
4. 环形缓冲区在系统设计中的应用场景有哪些？
5. 如何实现线程安全的环形缓冲区？
6. 环形缓冲区的优缺点是什么？
7. 如何选择合适的环形缓冲区大小？
8. 环形缓冲区在网络编程中的应用是什么？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习无锁环形缓冲区的实现
2. 了解环形缓冲区在Linux内核中的应用
3. 研究环形缓冲区在不同编程语言中的实现差异
4. 学习如何使用环形缓冲区实现生产者-消费者模式
5. 探索环形缓冲区在实时系统中的应用
6. 研究环形缓冲区的内存布局优化
7. 了解环形缓冲区在日志系统中的应用
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
