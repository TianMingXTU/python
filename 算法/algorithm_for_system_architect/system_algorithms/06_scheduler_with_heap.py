"""
文件名: 06_scheduler_with_heap.py
主题: 基于堆的任务调度器

学习目标:
1. 理解基于堆的任务调度器的工作原理
2. 理解优先级调度和延迟队列的实现
3. 理解它与系统设计的关系

核心概念详解:
- 任务调度器: 负责管理和执行任务的系统组件，根据一定的策略决定任务的执行顺序
- 优先级调度: 根据任务的优先级决定执行顺序的调度策略
- 延迟队列: 支持任务在指定时间后执行的队列结构
- 最小堆: 一种数据结构，用于高效地获取最小元素（或最高优先级元素）

相关概念:
- 时间轮: 另一种实现延迟队列的方法，适用于大量定时任务
- 线程池: 与任务调度器配合使用，用于并发执行任务
- 调度策略: 除了优先级调度外，还有先来先服务、短作业优先等策略

复杂度分析:
- 时间复杂度: 
  - 插入任务: O(log n)
  - 获取下一个任务: O(1)（堆顶元素）
  - 执行任务: O(1)
- 空间复杂度: O(n)，其中 n 是任务数量
- 最坏情况: 所有操作都是 O(log n)
- 平均情况: 插入和删除操作都是 O(log n)

工程意义:
- 在操作系统中用于进程调度
- 在分布式系统中用于任务协调
- 在消息队列中用于延迟消息处理
- 在实时系统中用于保证关键任务的及时执行

架构关联:
- 它如何影响系统性能: 高效的调度器可以减少任务等待时间，提高系统吞吐量
- 它如何影响扩展性: 基于堆的实现可以处理大量任务，支持系统横向扩展
- 它如何影响稳定性: 合理的优先级设置可以确保关键任务优先执行，提高系统稳定性

注意:
- 这是教学实现，接近工业级实现的核心逻辑
- 与真实工业实现的差异: 工业级实现会考虑线程安全、持久化、故障恢复等因素
"""

import heapq
import time
from datetime import datetime, timedelta

class Task:
    """任务类，包含任务的优先级、执行时间和执行函数"""
    def __init__(self, priority, execute_time, func, args=None, kwargs=None):
        """
        初始化任务
        
        Args:
            priority: 任务优先级，值越小优先级越高
            execute_time: 任务执行时间（时间戳）
            func: 要执行的函数
            args: 函数参数列表
            kwargs: 函数参数字典
        """
        self.priority = priority
        self.execute_time = execute_time
        self.func = func
        self.args = args or []
        self.kwargs = kwargs or {}
    
    def __lt__(self, other):
        """
        定义任务的比较方法，用于堆排序
        先比较执行时间，时间相同则比较优先级
        """
        if self.execute_time != other.execute_time:
            return self.execute_time < other.execute_time
        return self.priority < other.priority

class TaskScheduler:
    """基于堆的任务调度器"""
    def __init__(self):
        """初始化任务调度器"""
        self.tasks = []  # 使用堆存储任务
        self.is_running = False
    
    def add_task(self, priority, delay, func, args=None, kwargs=None):
        """
        添加任务到调度器
        
        Args:
            priority: 任务优先级，值越小优先级越高
            delay: 延迟执行时间（秒）
            func: 要执行的函数
            args: 函数参数列表
            kwargs: 函数参数字典
        """
        execute_time = time.time() + delay
        task = Task(priority, execute_time, func, args, kwargs)
        heapq.heappush(self.tasks, task)
        return task
    
    def add_task_at(self, priority, execute_time, func, args=None, kwargs=None):
        """
        在指定时间添加任务到调度器
        
        Args:
            priority: 任务优先级，值越小优先级越高
            execute_time: 任务执行时间（时间戳）
            func: 要执行的函数
            args: 函数参数列表
            kwargs: 函数参数字典
        """
        task = Task(priority, execute_time, func, args, kwargs)
        heapq.heappush(self.tasks, task)
        return task
    
    def get_next_task(self):
        """
        获取下一个要执行的任务
        
        Returns:
            Task: 下一个要执行的任务，如果没有任务则返回None
        """
        if not self.tasks:
            return None
        
        task = self.tasks[0]  # 堆顶元素是下一个要执行的任务
        current_time = time.time()
        
        if task.execute_time <= current_time:
            return heapq.heappop(self.tasks)
        return None
    
    def run(self, stop_event=None):
        """
        运行调度器
        
        Args:
            stop_event: 用于停止调度器的事件对象
        """
        self.is_running = True
        
        while self.is_running and (stop_event is None or not stop_event.is_set()):
            task = self.get_next_task()
            
            if task:
                # 执行任务
                try:
                    task.func(*task.args, **task.kwargs)
                except Exception as e:
                    print(f"执行任务时出错: {e}")
            else:
                # 没有任务或任务未到执行时间，短暂休眠
                if self.tasks:
                    next_task = self.tasks[0]
                    sleep_time = max(0, next_task.execute_time - time.time())
                    time.sleep(min(sleep_time, 0.1))  # 最多休眠0.1秒，避免长时间阻塞
                else:
                    time.sleep(0.1)
    
    def stop(self):
        """
        停止调度器
        """
        self.is_running = False

# 错误示例：使用列表而不是堆实现调度器
class BadTaskScheduler:
    """使用列表实现的任务调度器（错误示例）"""
    def __init__(self):
        self.tasks = []
    
    def add_task(self, priority, delay, func, args=None, kwargs=None):
        execute_time = time.time() + delay
        task = Task(priority, execute_time, func, args, kwargs)
        self.tasks.append(task)
    
    def get_next_task(self):
        if not self.tasks:
            return None
        
        # 每次都遍历整个列表寻找下一个任务，时间复杂度O(n)
        current_time = time.time()
        next_task = None
        next_index = -1
        
        for i, task in enumerate(self.tasks):
            if task.execute_time <= current_time:
                if next_task is None or (
                    task.execute_time < next_task.execute_time or
                    (task.execute_time == next_task.execute_time and task.priority < next_task.priority)
                ):
                    next_task = task
                    next_index = i
        
        if next_task:
            del self.tasks[next_index]
        return next_task

# 示例函数
def example_task(task_name, duration=1):
    """示例任务函数"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 执行任务: {task_name}")
    time.sleep(duration)
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 任务完成: {task_name}")

# 性能测试函数
def performance_test():
    """性能测试"""
    print("=== 性能测试 ===")
    
    # 测试基于堆的调度器
    heap_scheduler = TaskScheduler()
    start_time = time.time()
    
    # 添加10000个任务
    for i in range(10000):
        heap_scheduler.add_task(i % 10, i * 0.0001, lambda x: x, [i])
    
    # 获取所有任务
    count = 0
    while heap_scheduler.get_next_task():
        count += 1
    
    heap_time = time.time() - start_time
    print(f"基于堆的调度器: 添加和获取10000个任务耗时 {heap_time:.4f} 秒")
    
    # 测试基于列表的调度器（错误示例）
    bad_scheduler = BadTaskScheduler()
    start_time = time.time()
    
    # 添加1000个任务（注意：这里只添加1000个，因为列表实现效率低）
    for i in range(1000):
        bad_scheduler.add_task(i % 10, i * 0.001, lambda x: x, [i])
    
    # 获取所有任务
    count = 0
    while bad_scheduler.get_next_task():
        count += 1
    
    list_time = time.time() - start_time
    print(f"基于列表的调度器: 添加和获取1000个任务耗时 {list_time:.4f} 秒")
    print("=== 性能测试完成 ===")

# 主函数
if __name__ == "__main__":
    print("=== 基于堆的任务调度器示例 ===")
    
    # 创建调度器
    scheduler = TaskScheduler()
    
    # 添加任务
    print("添加任务...")
    
    # 高优先级任务，延迟0秒执行
    scheduler.add_task(1, 0, example_task, ["高优先级任务1"])
    
    # 低优先级任务，延迟0秒执行
    scheduler.add_task(5, 0, example_task, ["低优先级任务1"])
    
    # 高优先级任务，延迟1秒执行
    scheduler.add_task(1, 1, example_task, ["高优先级任务2"])
    
    # 低优先级任务，延迟1秒执行
    scheduler.add_task(5, 1, example_task, ["低优先级任务2"])
    
    # 高优先级任务，延迟2秒执行
    scheduler.add_task(1, 2, example_task, ["高优先级任务3"])
    
    print("开始执行任务...")
    
    # 运行调度器3秒
    import threading
    stop_event = threading.Event()
    
    # 在后台运行调度器
    scheduler_thread = threading.Thread(target=scheduler.run, args=(stop_event,))
    scheduler_thread.daemon = True
    scheduler_thread.start()
    
    # 等待3秒后停止
    time.sleep(3)
    stop_event.set()
    scheduler_thread.join()
    
    print("任务执行完成")
    
    # 运行性能测试
    performance_test()

# 架构视角总结:
"""
基于堆的任务调度器是系统设计中的重要组件，它具有以下优势：

1. 高效性：使用堆数据结构，任务的插入和获取操作都是O(log n)时间复杂度，适合处理大量任务
2. 灵活性：支持基于优先级和时间的调度策略
3. 可靠性：确保高优先级任务优先执行，关键任务及时处理

在实际系统中，任务调度器的应用场景包括：
- 操作系统的进程调度
- 分布式系统的任务协调
- 消息队列的延迟消息处理
- 实时系统的任务调度

架构师需要理解任务调度器的工作原理，以便在系统设计中选择合适的调度策略，平衡系统的性能、可靠性和资源利用率。
"""

# 面试问法:
"""
1. 如何实现一个任务调度器？
2. 基于堆的任务调度器与其他实现方式相比有什么优势？
3. 如何处理任务执行过程中的异常？
4. 如何实现一个支持延迟执行的任务队列？
5. 任务调度器在分布式系统中的应用场景有哪些？
"""

# 延伸学习建议:
"""
1. 学习时间轮算法，了解它如何更高效地处理大量定时任务
2. 研究线程池的实现，了解如何与任务调度器配合使用
3. 学习分布式任务调度系统的设计，如Apache Mesos、Kubernetes等
4. 了解实时操作系统中的调度策略
5. 实现一个支持任务优先级动态调整的调度器
"""
