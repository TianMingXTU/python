"""
文件名: 02_rate_limiter_sliding_window.py
主题: 滑动窗口限流算法（Sliding Window Rate Limiter）

学习目标:
1. 理解滑动窗口限流算法的工作原理
2. 掌握滑动窗口限流算法的实现方法
3. 理解滑动窗口限流算法在系统设计中的应用

核心概念详解:
- 滑动窗口限流：将时间划分为连续的、重叠的窗口，在每个窗口内限制请求数量
- 窗口大小：限流的时间窗口大小，如1秒、1分钟等
- 限流阈值：每个窗口内允许的最大请求数量
- 窗口滑动：窗口随着时间的推移而滑动，每次滑动的步长可以是固定的或动态的

相关概念:
- 限流：控制单位时间内的请求数量，防止系统过载
- 峰值流量：短时间内的大量请求
- 流量整形：平滑流量，避免突发流量对系统的冲击
- QPS：每秒查询率，衡量系统处理能力的指标

复杂度分析:
- 时间复杂度：O(1) 或 O(n)，取决于实现方式
- 空间复杂度：O(n)，需要存储窗口内的请求时间戳
- 最坏情况：O(n)，其中n是窗口内的请求数量

工程意义:
- 在API网关中限制请求频率
- 在Web服务器中防止DoS攻击
- 在微服务架构中保护服务不被过载
- 在数据库系统中限制查询频率

架构关联:
- 它如何影响系统性能：防止系统因过载而崩溃
- 它如何影响系统扩展性：允许系统根据实际情况调整限流阈值
- 它如何影响系统稳定性：平滑流量，减少系统波动

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异：工业级实现可能会使用更高效的数据结构和算法
"""

import time
from collections import deque

class SlidingWindowRateLimiter:
    """
    滑动窗口限流算法实现
    
    特性:
    - 支持设置窗口大小和限流阈值
    - 支持检查请求是否允许
    - 支持重置窗口
    """
    
    def __init__(self, window_size, max_requests):
        """
        初始化滑动窗口限流算法
        
        参数:
        - window_size: 窗口大小（秒）
        - max_requests: 每个窗口内允许的最大请求数量
        """
        self.window_size = window_size
        self.max_requests = max_requests
        self.requests = deque()  # 存储请求时间戳
    
    def allow_request(self):
        """
        检查请求是否允许
        
        返回:
        - bool: 如果请求允许，返回True；否则返回False
        """
        current_time = time.time()
        
        # 移除窗口外的请求
        while self.requests and current_time - self.requests[0] > self.window_size:
            self.requests.popleft()
        
        # 检查请求数量是否超过阈值
        if len(self.requests) < self.max_requests:
            self.requests.append(current_time)
            return True
        else:
            return False
    
    def get_current_count(self):
        """
        获取当前窗口的请求计数
        
        返回:
        - int: 当前窗口的请求计数
        """
        current_time = time.time()
        
        # 移除窗口外的请求
        while self.requests and current_time - self.requests[0] > self.window_size:
            self.requests.popleft()
        
        return len(self.requests)
    
    def reset(self):
        """
        重置限流计数器
        """
        self.requests.clear()


# 错误示例
class BuggySlidingWindowRateLimiter:
    """
    有问题的滑动窗口限流算法实现
    
    问题:
    1. 没有及时清理窗口外的请求，导致内存使用不断增加
    2. 实现逻辑错误，可能导致限流不准确
    """
    
    def __init__(self, window_size, max_requests):
        self.window_size = window_size
        self.max_requests = max_requests
        self.requests = []  # 存储请求时间戳
    
    def allow_request(self):
        # 错误：没有及时清理窗口外的请求
        current_time = time.time()
        
        # 检查请求数量是否超过阈值
        # 错误：没有过滤窗口外的请求
        if len(self.requests) < self.max_requests:
            self.requests.append(current_time)
            return True
        else:
            return False


# 示例运行
if __name__ == "__main__":
    print("=== 滑动窗口限流算法示例 ===")
    
    # 创建滑动窗口限流实例
    limiter = SlidingWindowRateLimiter(window_size=1, max_requests=5)  # 1秒窗口，最多5个请求
    
    print("测试滑动窗口限流:")
    print("窗口大小: 1秒, 限流阈值: 5")
    
    # 测试在一个窗口内的请求
    print("\n测试窗口内请求:")
    for i in range(7):
        allowed = limiter.allow_request()
        print(f"请求 {i+1}: {'允许' if allowed else '拒绝'}")
        time.sleep(0.1)  # 等待100毫秒
    
    # 等待部分窗口时间
    print("\n等待0.5秒...")
    time.sleep(0.5)
    
    # 测试窗口滑动后的请求
    print("\n测试窗口滑动后的请求:")
    for i in range(4):
        allowed = limiter.allow_request()
        print(f"请求 {i+1}: {'允许' if allowed else '拒绝'}")
        time.sleep(0.1)
    
    # 示例：API网关中的应用
    print("\n=== API网关中的应用示例 ===")
    
    # 模拟API请求
    def simulate_api_request(user_id):
        # 为每个用户创建一个限流实例
        if user_id not in limiters:
            limiters[user_id] = SlidingWindowRateLimiter(window_size=60, max_requests=100)  # 每分钟100个请求
        
        if limiters[user_id].allow_request():
            print(f"用户 {user_id} 的请求被允许")
            # 处理API请求
            return True
        else:
            print(f"用户 {user_id} 的请求被拒绝（超过限流阈值）")
            return False
    
    # 初始化用户限流字典
    limiters = {}
    
    # 模拟用户请求
    print("模拟用户请求:")
    for i in range(120):
        user_id = i % 3  # 3个用户
        simulate_api_request(user_id)
        if i % 10 == 9:
            print(f"\n用户请求统计:")
            for user in limiters:
                print(f"用户 {user}: {limiters[user].get_current_count()} 次请求")
        time.sleep(0.1)


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    
    # 测试不同窗口大小的性能
    window_sizes = [0.1, 1, 10]
    max_requests = 1000
    
    for window_size in window_sizes:
        print(f"\n测试窗口大小为 {window_size} 秒的性能:")
        
        limiter = SlidingWindowRateLimiter(window_size=window_size, max_requests=max_requests)
        
        # 测试允许请求的性能
        start_time = time.time()
        count = 0
        while count < max_requests:
            if limiter.allow_request():
                count += 1
        allow_time = time.time() - start_time
        print(f"处理 {max_requests} 个允许的请求耗时: {allow_time:.4f} 秒")
        
        # 测试拒绝请求的性能
        start_time = time.time()
        count = 0
        while count < 1000:
            limiter.allow_request()
            count += 1
        deny_time = time.time() - start_time
        print(f"处理 1000 个拒绝的请求耗时: {deny_time:.4f} 秒")
        
        # 测试内存使用
        import sys
        memory_usage = sys.getsizeof(limiter.requests) / 1024  # KB
        print(f"内存使用: {memory_usage:.2f} KB")


# 架构视角总结
"""
滑动窗口限流算法在系统架构中的应用：

1. API网关：
   - 限制每个用户的请求频率
   - 防止API滥用
   - 保护后端服务不被过载

2. Web服务器：
   - 防止DoS攻击
   - 平滑流量，减少服务器波动
   - 确保服务质量

3. 微服务架构：
   - 服务间调用的速率限制
   - 防止级联故障
   - 确保系统整体稳定性

4. 数据库系统：
   - 限制查询频率，防止数据库过载
   - 保护数据库性能
   - 确保数据一致性

5. 缓存系统：
   - 限制缓存访问频率
   - 防止缓存击穿
   - 保护缓存服务

设计考虑因素：
- 窗口大小：根据业务需求选择合适的窗口大小
- 限流阈值：根据系统处理能力设置合理的阈值
- 数据结构选择：使用高效的数据结构存储请求时间戳
- 内存使用：在内存受限的环境中需要考虑内存使用
- 性能优化：在高并发场景下需要优化限流算法的性能
- 分布式部署：在分布式环境中需要考虑如何同步窗口数据
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是滑动窗口限流算法？它的工作原理是什么？
2. 滑动窗口限流算法与固定窗口限流算法的区别是什么？
3. 滑动窗口限流算法如何解决固定窗口的边界突发流量问题？
4. 如何实现滑动窗口限流算法？
5. 滑动窗口限流算法的时间复杂度和空间复杂度是多少？
6. 如何在分布式环境中实现滑动窗口限流？
7. 滑动窗口限流算法在系统设计中的应用场景有哪些？
8. 如何选择合适的窗口大小和限流阈值？
9. 如何优化滑动窗口限流算法的性能？
10. 滑动窗口限流算法的优缺点是什么？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习令牌桶限流算法，它可以更平滑地处理流量
2. 了解漏桶限流算法，它可以平滑流量并控制输出速率
3. 研究如何在分布式系统中实现限流
4. 了解Redis在限流中的应用
5. 研究限流算法在微服务架构中的最佳实践
6. 学习如何根据系统负载动态调整限流阈值
7. 了解限流算法在实时监控系统中的应用
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
