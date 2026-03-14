"""
文件名: 02_task_scheduler.py
主题: 完整任务调度系统

学习目标:
1. 理解如何构建一个完整的任务调度系统
2. 理解任务调度器与线程池的集成
3. 理解任务调度系统在真实应用中的使用方式

核心概念详解:
- 任务调度系统: 一个完整的系统，用于管理、调度和执行任务
- 线程池: 一组预先创建的线程，用于并发执行任务
- 任务队列: 存储待执行任务的数据结构
- 调度策略: 决定任务执行顺序的规则
- 任务状态管理: 跟踪任务的执行状态

相关概念:
- 阻塞队列: 用于线程池和任务调度器之间的通信
- 任务优先级: 决定任务执行顺序的重要因素
- 延迟任务: 在指定时间后执行的任务
- 任务依赖: 一个任务的执行依赖于另一个任务的完成

复杂度分析:
- 时间复杂度: 
  - 任务添加: O(log n)（使用堆）
  - 任务获取: O(1)（堆顶元素）
  - 任务执行: O(1)（线程池执行）
- 空间复杂度: O(n)，其中 n 是任务数量
- 最坏情况: 所有操作都是 O(log n)
- 平均情况: 插入和删除操作都是 O(log n)

工程意义:
- 在后端服务中用于处理异步任务
- 在数据处理系统中用于批处理作业
- 在实时系统中用于定时任务
- 在分布式系统中用于任务协调

架构关联:
- 它如何影响系统性能: 高效的任务调度系统可以提高系统吞吐量和响应速度
- 它如何影响扩展性: 支持动态调整线程池大小，适应不同的负载
- 它如何影响稳定性: 合理的错误处理和任务重试机制可以提高系统稳定性

注意:
- 这是教学实现，接近工业级实现的核心逻辑
- 与真实工业实现的差异: 工业级实现会考虑持久化、故障恢复、监控等因素
"""

import heapq
import time
import threading
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from queue import Queue

class Task:
    """任务类，包含任务的优先级、执行时间和执行函数"""
    def __init__(self, task_id, priority, delay, func, args=None, kwargs=None):
        """
        初始化任务
        
        Args:
            task_id: 任务唯一标识符
            priority: 任务优先级，值越小优先级越高
            delay: 延迟执行时间（秒）
            func: 要执行的函数
            args: 函数参数列表
            kwargs: 函数参数字典
        """
        self.task_id = task_id
        self.priority = priority
        self.execute_time = time.time() + delay
        self.func = func
        self.args = args or []
        self.kwargs = kwargs or {}
        self.status = "PENDING"  # PENDING, RUNNING, COMPLETED, FAILED
        self.result = None
        self.error = None
    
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
    def __init__(self, thread_pool_size=4):
        """
        初始化任务调度器
        
        Args:
            thread_pool_size: 线程池大小
        """
        self.tasks = []  # 使用堆存储任务
        self.task_map = {}  # 用于通过task_id快速查找任务
        self.is_running = False
        self.thread_pool = ThreadPoolExecutor(max_workers=thread_pool_size)
        self.task_queue = Queue()  # 线程池任务队列
        self.lock = threading.RLock()  # 用于线程安全操作
        self.condition = threading.Condition(self.lock)  # 用于线程间通信
    
    def add_task(self, task_id, priority, delay, func, args=None, kwargs=None):
        """
        添加任务到调度器
        
        Args:
            task_id: 任务唯一标识符
            priority: 任务优先级，值越小优先级越高
            delay: 延迟执行时间（秒）
            func: 要执行的函数
            args: 函数参数列表
            kwargs: 函数参数字典
        
        Returns:
            Task: 添加的任务对象
        """
        task = Task(task_id, priority, delay, func, args, kwargs)
        
        with self.lock:
            heapq.heappush(self.tasks, task)
            self.task_map[task_id] = task
            self.condition.notify()  # 通知调度线程有新任务
        
        return task
    
    def get_task_status(self, task_id):
        """
        获取任务状态
        
        Args:
            task_id: 任务唯一标识符
        
        Returns:
            dict: 任务状态信息
        """
        with self.lock:
            if task_id not in self.task_map:
                return None
            task = self.task_map[task_id]
            return {
                "task_id": task.task_id,
                "status": task.status,
                "result": task.result,
                "error": task.error
            }
    
    def cancel_task(self, task_id):
        """
        取消任务
        
        Args:
            task_id: 任务唯一标识符
        
        Returns:
            bool: 是否取消成功
        """
        with self.lock:
            if task_id not in self.task_map:
                return False
            task = self.task_map[task_id]
            if task.status != "PENDING":
                return False
            # 标记任务为已取消
            task.status = "CANCELLED"
            del self.task_map[task_id]
            # 注意：这里没有从堆中删除任务，而是在获取任务时跳过已取消的任务
            return True
    
    def _get_next_task(self):
        """
        获取下一个要执行的任务
        
        Returns:
            Task: 下一个要执行的任务，如果没有任务则返回None
        """
        with self.lock:
            while self.tasks:
                task = self.tasks[0]
                current_time = time.time()
                
                if task.status == "CANCELLED":
                    # 跳过已取消的任务
                    heapq.heappop(self.tasks)
                    continue
                
                if task.execute_time <= current_time:
                    task = heapq.heappop(self.tasks)
                    if task.status == "PENDING":
                        task.status = "RUNNING"
                        return task
                else:
                    # 任务未到执行时间
                    return None
            return None
    
    def _execute_task(self, task):
        """
        执行任务
        
        Args:
            task: 要执行的任务
        """
        try:
            task.result = task.func(*task.args, **task.kwargs)
            task.status = "COMPLETED"
        except Exception as e:
            task.error = str(e)
            task.status = "FAILED"
        finally:
            # 从任务映射中删除已完成的任务
            with self.lock:
                if task.task_id in self.task_map:
                    del self.task_map[task.task_id]
    
    def run(self):
        """
        运行调度器
        """
        self.is_running = True
        
        while self.is_running:
            task = self._get_next_task()
            
            if task:
                # 提交任务到线程池
                self.thread_pool.submit(self._execute_task, task)
            else:
                # 没有任务或任务未到执行时间，等待
                with self.lock:
                    if not self.tasks:
                        # 没有任务，等待新任务
                        self.condition.wait()
                    else:
                        # 计算下一个任务的等待时间
                        next_task = self.tasks[0]
                        wait_time = max(0, next_task.execute_time - time.time())
                        self.condition.wait(wait_time)
    
    def stop(self):
        """
        停止调度器
        """
        self.is_running = False
        with self.lock:
            self.condition.notify()  # 唤醒等待的线程
        self.thread_pool.shutdown(wait=True)

# 错误示例：没有使用线程池的任务调度器
class BadTaskScheduler:
    """没有使用线程池的任务调度器（错误示例）"""
    def __init__(self):
        self.tasks = []
        self.is_running = False
    
    def add_task(self, task_id, priority, delay, func, args=None, kwargs=None):
        task = Task(task_id, priority, delay, func, args, kwargs)
        heapq.heappush(self.tasks, task)
    
    def run(self):
        self.is_running = True
        while self.is_running:
            if not self.tasks:
                time.sleep(0.1)
                continue
            
            task = self.tasks[0]
            current_time = time.time()
            
            if task.execute_time <= current_time:
                task = heapq.heappop(self.tasks)
                # 直接在调度线程中执行任务，会阻塞调度器
                try:
                    task.func(*task.args, **task.kwargs)
                except Exception as e:
                    print(f"执行任务时出错: {e}")
            else:
                time.sleep(0.1)

# 示例任务函数
def data_processing_task(task_id, data_size):
    """数据处理任务"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始处理任务 {task_id}，数据大小: {data_size}MB")
    # 模拟数据处理时间
    time.sleep(data_size * 0.1)
    result = f"任务 {task_id} 处理完成，处理了 {data_size}MB 数据"
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {result}")
    return result

def error_task(task_id):
    """会抛出错误的任务"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始执行任务 {task_id}")
    # 模拟错误
    raise ValueError(f"任务 {task_id} 执行失败")

# 性能测试函数
def performance_test():
    """性能测试"""
    print("=== 性能测试 ===")
    
    scheduler = TaskScheduler(thread_pool_size=8)
    start_time = time.time()
    
    # 添加100个任务
    for i in range(100):
        scheduler.add_task(
            task_id=f"task_{i}",
            priority=i % 10,
            delay=i * 0.01,
            func=data_processing_task,
            args=[f"task_{i}", 1]
        )
    
    # 启动调度器
    scheduler_thread = threading.Thread(target=scheduler.run)
    scheduler_thread.daemon = True
    scheduler_thread.start()
    
    # 等待所有任务完成
    time.sleep(15)
    
    # 停止调度器
    scheduler.stop()
    scheduler_thread.join()
    
    total_time = time.time() - start_time
    print(f"执行100个任务耗时 {total_time:.2f} 秒")
    print("=== 性能测试完成 ===")

# 主函数
if __name__ == "__main__":
    print("=== 完整任务调度系统示例 ===")
    
    # 创建调度器
    scheduler = TaskScheduler(thread_pool_size=4)
    
    # 启动调度器
    scheduler_thread = threading.Thread(target=scheduler.run)
    scheduler_thread.daemon = True
    scheduler_thread.start()
    
    # 添加任务
    print("添加任务...")
    
    # 高优先级任务，立即执行
    task1 = scheduler.add_task(
        task_id="high_priority_1",
        priority=1,
        delay=0,
        func=data_processing_task,
        args=["high_priority_1", 3]
    )
    
    # 低优先级任务，立即执行
    task2 = scheduler.add_task(
        task_id="low_priority_1",
        priority=5,
        delay=0,
        func=data_processing_task,
        args=["low_priority_1", 2]
    )
    
    # 延迟任务，2秒后执行
    task3 = scheduler.add_task(
        task_id="delayed_task_1",
        priority=3,
        delay=2,
        func=data_processing_task,
        args=["delayed_task_1", 1]
    )
    
    # 会出错的任务
    task4 = scheduler.add_task(
        task_id="error_task_1",
        priority=2,
        delay=1,
        func=error_task,
        args=["error_task_1"]
    )
    
    # 取消一个任务
    task5 = scheduler.add_task(
        task_id="cancel_task_1",
        priority=4,
        delay=5,
        func=data_processing_task,
        args=["cancel_task_1", 1]
    )
    
    print("取消任务 cancel_task_1...")
    scheduler.cancel_task("cancel_task_1")
    
    # 监控任务状态
    print("\n监控任务状态...")
    for i in range(10):
        time.sleep(0.5)
        for task_id in ["high_priority_1", "low_priority_1", "delayed_task_1", "error_task_1", "cancel_task_1"]:
            status = scheduler.get_task_status(task_id)
            if status:
                print(f"任务 {task_id} 状态: {status['status']}")
        print("---")
    
    # 等待所有任务完成
    time.sleep(5)
    
    # 停止调度器
    scheduler.stop()
    scheduler_thread.join()
    
    print("\n所有任务处理完成")
    
    # 运行性能测试
    performance_test()

# 架构视角总结:
"""
完整的任务调度系统是现代软件架构中的重要组件，它具有以下特点：

1. 高效性：使用堆数据结构进行任务调度，结合线程池进行并发执行
2. 可靠性：支持任务状态管理、错误处理和任务取消
3. 灵活性：支持优先级调度和延迟任务
4. 可扩展性：线程池大小可配置，适应不同的负载

在实际系统中，任务调度系统的应用场景包括：
- 后端服务的异步任务处理
- 数据处理系统的批处理作业
- 实时系统的定时任务
- 分布式系统的任务协调

架构师需要理解任务调度系统的设计原理，以便在系统设计中选择合适的调度策略和线程池配置，平衡系统的性能、可靠性和资源利用率。
"""

# 面试问法:
"""
1. 如何设计一个高性能的任务调度系统？
2. 任务调度器中为什么使用堆而不是其他数据结构？
3. 线程池和任务调度器的关系是什么？
4. 如何处理任务执行过程中的异常？
5. 如何实现任务的优先级调度和延迟执行？
6. 任务调度系统在分布式环境中会面临哪些挑战？
"""

# 延伸学习建议:
"""
1. 学习分布式任务调度系统的设计，如Apache Airflow、Celery等
2. 研究线程池的实现原理和最佳实践
3. 了解时间轮算法，用于更高效地处理大量定时任务
4. 学习任务依赖关系的管理和调度
5. 研究任务调度系统的监控和告警机制
6. 实现一个支持任务重试和失败处理的调度系统
"""
