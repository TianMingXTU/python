"""
文件名: 05_rate_limiter_demo.py
主题: 限流器演示系统

学习目标:
1. 理解不同限流算法的工作原理
2. 理解限流器在系统设计中的应用
3. 理解如何选择合适的限流算法

核心概念详解:
- 限流: 控制系统处理请求的速率，防止系统过载
- 固定窗口: 将时间划分为固定大小的窗口，统计每个窗口内的请求数量
- 滑动窗口: 基于时间滑动的窗口，更精确地控制请求速率
- 令牌桶: 以固定速率向桶中添加令牌，请求需要获取令牌才能被处理
- 漏桶: 以固定速率处理请求，平滑突发流量

相关概念:
- 流量整形: 平滑突发流量，使流量更均匀
- 突发流量: 短时间内大量请求的情况
- 服务降级: 当系统负载过高时，降低服务质量以保证系统稳定
- 熔断: 当系统故障时，暂时停止服务以避免级联故障

复杂度分析:
- 固定窗口: 
  - 时间复杂度: O(1)
  - 空间复杂度: O(1)
- 滑动窗口: 
  - 时间复杂度: O(n)，其中 n 是窗口内的时间槽数量
  - 空间复杂度: O(n)
- 令牌桶: 
  - 时间复杂度: O(1)
  - 空间复杂度: O(1)

工程意义:
- 保护系统不被过载
- 确保服务质量
- 防止恶意攻击
- 合理分配资源

架构关联:
- 它如何影响系统性能: 适当的限流可以保护系统，提高整体性能
- 它如何影响扩展性: 限流策略需要考虑系统的横向扩展
- 它如何影响稳定性: 限流是系统稳定性的重要保障

注意:
- 这是教学实现，接近工业级实现的核心逻辑
- 与真实工业实现的差异: 工业级实现会考虑分布式环境、并发安全等因素
"""

import time
import threading
from collections import deque

class FixedWindowRateLimiter:
    """固定窗口限流器"""
    def __init__(self, max_requests, window_seconds):
        """
        初始化固定窗口限流器
        
        Args:
            max_requests: 每个窗口的最大请求数
            window_seconds: 窗口大小（秒）
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.current_window = int(time.time() // window_seconds)
        self.request_count = 0
        self.lock = threading.RLock()
    
    def is_allowed(self):
        """
        判断请求是否被允许
        
        Returns:
            bool: 如果请求被允许返回True，否则返回False
        """
        with self.lock:
            current_time = int(time.time() // self.window_seconds)
            
            # 进入新窗口，重置计数器
            if current_time != self.current_window:
                self.current_window = current_time
                self.request_count = 0
            
            # 检查是否超过限制
            if self.request_count < self.max_requests:
                self.request_count += 1
                return True
            return False

class SlidingWindowRateLimiter:
    """滑动窗口限流器"""
    def __init__(self, max_requests, window_seconds, granularity=10):
        """
        初始化滑动窗口限流器
        
        Args:
            max_requests: 每个窗口的最大请求数
            window_seconds: 窗口大小（秒）
            granularity: 时间槽数量
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.granularity = granularity
        self.slot_seconds = window_seconds / granularity
        self.slots = deque([0] * granularity, maxlen=granularity)
        self.total_requests = 0
        self.lock = threading.RLock()
    
    def is_allowed(self):
        """
        判断请求是否被允许
        
        Returns:
            bool: 如果请求被允许返回True，否则返回False
        """
        with self.lock:
            current_time = time.time()
            
            # 计算当前时间槽
            current_slot = int(current_time / self.slot_seconds) % self.granularity
            
            # 移除过期的时间槽
            while self.slots and (current_time - self.slots[0][0]) > self.window_seconds:
                self.total_requests -= self.slots[0][1]
                self.slots.popleft()
            
            # 检查是否超过限制
            if self.total_requests < self.max_requests:
                # 添加当前请求
                if not self.slots or self.slots[-1][0] != current_slot:
                    self.slots.append((current_slot, 1))
                else:
                    self.slots[-1] = (current_slot, self.slots[-1][1] + 1)
                self.total_requests += 1
                return True
            return False

class TokenBucketRateLimiter:
    """令牌桶限流器"""
    def __init__(self, capacity, fill_rate):
        """
        初始化令牌桶限流器
        
        Args:
            capacity: 令牌桶容量
            fill_rate: 令牌填充速率（个/秒）
        """
        self.capacity = capacity
        self.fill_rate = fill_rate
        self.tokens = capacity
        self.last_fill_time = time.time()
        self.lock = threading.RLock()
    
    def _refill(self):
        """
        填充令牌
        """
        current_time = time.time()
        elapsed = current_time - self.last_fill_time
        new_tokens = elapsed * self.fill_rate
        
        if new_tokens > 0:
            self.tokens = min(self.capacity, self.tokens + new_tokens)
            self.last_fill_time = current_time
    
    def is_allowed(self, tokens=1):
        """
        判断请求是否被允许
        
        Args:
            tokens: 请求需要的令牌数
        
        Returns:
            bool: 如果请求被允许返回True，否则返回False
        """
        with self.lock:
            self._refill()
            
            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            return False

class LeakyBucketRateLimiter:
    """漏桶限流器"""
    def __init__(self, capacity, leak_rate):
        """
        初始化漏桶限流器
        
        Args:
            capacity: 漏桶容量
            leak_rate: 漏出速率（个/秒）
        """
        self.capacity = capacity
        self.leak_rate = leak_rate
        self.current_volume = 0
        self.last_leak_time = time.time()
        self.lock = threading.RLock()
    
    def _leak(self):
        """
        漏出请求
        """
        current_time = time.time()
        elapsed = current_time - self.last_leak_time
        leaked = elapsed * self.leak_rate
        
        if leaked > 0:
            self.current_volume = max(0, self.current_volume - leaked)
            self.last_leak_time = current_time
    
    def is_allowed(self):
        """
        判断请求是否被允许
        
        Returns:
            bool: 如果请求被允许返回True，否则返回False
        """
        with self.lock:
            self._leak()
            
            if self.current_volume < self.capacity:
                self.current_volume += 1
                return True
            return False

# 错误示例：没有考虑并发安全的限流器
class BadRateLimiter:
    """没有考虑并发安全的限流器（错误示例）"""
    def __init__(self, max_requests, window_seconds):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.current_window = int(time.time() // window_seconds)
        self.request_count = 0
    
    def is_allowed(self):
        # 没有加锁，在并发场景下会出现竞态条件
        current_time = int(time.time() // self.window_seconds)
        
        if current_time != self.current_window:
            self.current_window = current_time
            self.request_count = 0
        
        if self.request_count < self.max_requests:
            self.request_count += 1
            return True
        return False

# 示例：API限流中间件
class APIRateLimiter:
    """API限流中间件"""
    def __init__(self, strategy, **kwargs):
        """
        初始化API限流中间件
        
        Args:
            strategy: 限流策略（fixed_window, sliding_window, token_bucket, leaky_bucket）
            **kwargs: 限流参数
        """
        if strategy == "fixed_window":
            self.limiter = FixedWindowRateLimiter(
                kwargs.get("max_requests"),
                kwargs.get("window_seconds")
            )
        elif strategy == "sliding_window":
            self.limiter = SlidingWindowRateLimiter(
                kwargs.get("max_requests"),
                kwargs.get("window_seconds"),
                kwargs.get("granularity", 10)
            )
        elif strategy == "token_bucket":
            self.limiter = TokenBucketRateLimiter(
                kwargs.get("capacity"),
                kwargs.get("fill_rate")
            )
        elif strategy == "leaky_bucket":
            self.limiter = LeakyBucketRateLimiter(
                kwargs.get("capacity"),
                kwargs.get("leak_rate")
            )
        else:
            raise ValueError(f"Unknown strategy: {strategy}")
    
    def process_request(self, request_id):
        """
        处理请求
        
        Args:
            request_id: 请求ID
        
        Returns:
            bool: 如果请求被允许返回True，否则返回False
        """
        if self.limiter.is_allowed():
            print(f"请求 {request_id} 被允许")
            return True
        else:
            print(f"请求 {request_id} 被拒绝")
            return False

# 性能测试函数
def performance_test():
    """性能测试"""
    print("=== 性能测试 ===")
    
    # 测试不同限流算法的性能
    strategies = [
        ("fixed_window", FixedWindowRateLimiter(1000, 1)),
        ("sliding_window", SlidingWindowRateLimiter(1000, 1)),
        ("token_bucket", TokenBucketRateLimiter(1000, 1000)),
        ("leaky_bucket", LeakyBucketRateLimiter(1000, 1000))
    ]
    
    for name, limiter in strategies:
        print(f"\n测试 {name}:")
        
        # 测试10000次请求
        start_time = time.time()
        allowed = 0
        for i in range(10000):
            if limiter.is_allowed():
                allowed += 1
        end_time = time.time()
        
        print(f"处理10000次请求耗时: {end_time - start_time:.4f} 秒")
        print(f"允许的请求数: {allowed}")
    
    print("=== 性能测试完成 ===")

# 并发测试函数
def concurrency_test():
    """
    并发测试
    """
    print("\n=== 并发测试 ===")
    
    # 测试固定窗口限流器的并发性能
    limiter = FixedWindowRateLimiter(100, 1)
    allowed_count = 0
    lock = threading.Lock()
    
    def test_request():
        nonlocal allowed_count
        for i in range(10):
            if limiter.is_allowed():
                with lock:
                    allowed_count += 1
            time.sleep(0.001)
    
    # 创建20个线程
    threads = []
    for i in range(20):
        t = threading.Thread(target=test_request)
        threads.append(t)
        t.start()
    
    # 等待所有线程完成
    for t in threads:
        t.join()
    
    print(f"并发测试结果: 允许 {allowed_count} 个请求")
    print("=== 并发测试完成 ===")

# 主函数
if __name__ == "__main__":
    print("=== 限流器演示系统 ===")
    
    # 示例1：固定窗口限流器
    print("\n示例1：固定窗口限流器")
    fixed_window_limiter = FixedWindowRateLimiter(5, 1)  # 1秒内最多5个请求
    
    for i in range(10):
        print(f"请求 {i+1}: {fixed_window_limiter.is_allowed()}")
        time.sleep(0.1)
    
    # 等待窗口刷新
    time.sleep(1)
    print("\n窗口刷新后:")
    for i in range(5):
        print(f"请求 {i+1}: {fixed_window_limiter.is_allowed()}")
    
    # 示例2：滑动窗口限流器
    print("\n示例2：滑动窗口限流器")
    sliding_window_limiter = SlidingWindowRateLimiter(5, 1)  # 1秒内最多5个请求
    
    for i in range(10):
        print(f"请求 {i+1}: {sliding_window_limiter.is_allowed()}")
        time.sleep(0.1)
    
    # 示例3：令牌桶限流器
    print("\n示例3：令牌桶限流器")
    token_bucket_limiter = TokenBucketRateLimiter(5, 2)  # 容量5，每秒填充2个令牌
    
    # 突发请求
    print("突发请求:")
    for i in range(7):
        print(f"请求 {i+1}: {token_bucket_limiter.is_allowed()}")
    
    # 等待令牌填充
    print("\n等待令牌填充:")
    time.sleep(3)
    for i in range(5):
        print(f"请求 {i+1}: {token_bucket_limiter.is_allowed()}")
    
    # 示例4：漏桶限流器
    print("\n示例4：漏桶限流器")
    leaky_bucket_limiter = LeakyBucketRateLimiter(5, 2)  # 容量5，每秒漏出2个请求
    
    # 突发请求
    print("突发请求:")
    for i in range(7):
        print(f"请求 {i+1}: {leaky_bucket_limiter.is_allowed()}")
    
    # 等待漏出
    print("\n等待漏出:")
    time.sleep(3)
    for i in range(5):
        print(f"请求 {i+1}: {leaky_bucket_limiter.is_allowed()}")
    
    # 示例5：API限流中间件
    print("\n示例5：API限流中间件")
    api_limiter = APIRateLimiter(
        "token_bucket",
        capacity=10,
        fill_rate=5
    )
    
    for i in range(15):
        api_limiter.process_request(f"req_{i+1}")
        time.sleep(0.1)
    
    # 运行性能测试
    performance_test()
    
    # 运行并发测试
    concurrency_test()

# 架构视角总结:
"""
限流器是系统设计中的重要组件，它具有以下作用：

1. 保护系统: 防止系统被过多请求压垮，确保系统的稳定性
2. 资源分配: 合理分配系统资源，提高资源利用率
3. 服务质量: 确保服务质量，避免因过载而导致的响应延迟
4. 安全防护: 防止恶意攻击，如DDoS攻击

在实际系统中，限流器的应用场景包括：
- API网关: 对外部请求进行限流
- 微服务: 对服务间调用进行限流
- 数据库: 对数据库请求进行限流
- 缓存: 对缓存访问进行限流

架构师需要根据系统的特点选择合适的限流算法：
- 固定窗口: 实现简单，适合对精度要求不高的场景
- 滑动窗口: 精度更高，适合对精度要求较高的场景
- 令牌桶: 支持突发流量，适合流量波动较大的场景
- 漏桶: 平滑流量，适合对流量稳定性要求较高的场景

同时，架构师还需要考虑限流策略的分布式实现、动态调整和监控等因素，以确保限流策略的有效性和可靠性。
"""

# 面试问法:
"""
1. 什么是限流？为什么需要限流？
2. 常见的限流算法有哪些？它们的优缺点是什么？
3. 如何在分布式系统中实现限流？
4. 如何根据系统特点选择合适的限流算法？
5. 限流与熔断、降级的关系是什么？
6. 如何监控和调整限流策略？
"""

# 延伸学习建议:
"""
1. 学习分布式限流的实现，如基于Redis的限流
2. 研究限流在微服务架构中的应用
3. 了解限流与服务网格的集成
4. 实现一个动态调整限流参数的系统
5. 学习限流在云原生环境中的应用
"""
