"""
文件名: 03_rate_limiter_token_bucket.py
主题: 令牌桶限流算法（Token Bucket Rate Limiter）

学习目标:
1. 理解令牌桶限流算法的工作原理
2. 掌握令牌桶限流算法的实现方法
3. 理解令牌桶限流算法在系统设计中的应用

核心概念详解:
- 令牌桶限流：系统以恒定的速率往桶里放入令牌，每次请求需要从桶中获取一个令牌
- 令牌生成速率：单位时间内生成的令牌数量
- 桶容量：桶中最多可以存储的令牌数量
- 令牌：请求通过的凭证，每次请求需要消耗一个令牌

相关概念:
- 限流：控制单位时间内的请求数量，防止系统过载
- 峰值流量：短时间内的大量请求
- 流量整形：平滑流量，避免突发流量对系统的冲击
- QPS：每秒查询率，衡量系统处理能力的指标

复杂度分析:
- 时间复杂度：O(1)，每次检查和更新操作都是常数时间
- 空间复杂度：O(1)，只需要存储当前令牌数量和最后更新时间
- 最坏情况：与平均情况相同，均为O(1)

工程意义:
- 在API网关中限制请求频率
- 在Web服务器中防止DoS攻击
- 在微服务架构中保护服务不被过载
- 在数据库系统中限制查询频率

架构关联:
- 它如何影响系统性能：防止系统因过载而崩溃
- 它如何影响系统扩展性：允许系统根据实际情况调整令牌生成速率
- 它如何影响系统稳定性：平滑流量，减少系统波动

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异：工业级实现可能会使用更高效的算法和数据结构
"""

import time

class TokenBucketRateLimiter:
    """
    令牌桶限流算法实现
    
    特性:
    - 支持设置令牌生成速率和桶容量
    - 支持检查请求是否允许
    - 支持重置令牌桶
    """
    
    def __init__(self, rate, capacity):
        """
        初始化令牌桶限流算法
        
        参数:
        - rate: 令牌生成速率（个/秒）
        - capacity: 桶容量
        """
        self.rate = rate  # 令牌生成速率（个/秒）
        self.capacity = capacity  # 桶容量
        self.tokens = capacity  # 当前令牌数量
        self.last_refill_time = time.time()  # 最后填充令牌的时间
    
    def _refill_tokens(self):
        """
        填充令牌
        """
        current_time = time.time()
        time_elapsed = current_time - self.last_refill_time
        # 计算需要填充的令牌数量
        tokens_to_add = time_elapsed * self.rate
        # 更新令牌数量，不超过桶容量
        self.tokens = min(self.capacity, self.tokens + tokens_to_add)
        # 更新最后填充时间
        self.last_refill_time = current_time
    
    def allow_request(self):
        """
        检查请求是否允许
        
        返回:
        - bool: 如果请求允许，返回True；否则返回False
        """
        # 填充令牌
        self._refill_tokens()
        
        # 检查是否有足够的令牌
        if self.tokens >= 1:
            # 消耗一个令牌
            self.tokens -= 1
            return True
        else:
            return False
    
    def get_current_tokens(self):
        """
        获取当前令牌数量
        
        返回:
        - float: 当前令牌数量
        """
        # 填充令牌
        self._refill_tokens()
        return self.tokens
    
    def reset(self):
        """
        重置令牌桶
        """
        self.tokens = self.capacity
        self.last_refill_time = time.time()


# 错误示例
class BuggyTokenBucketRateLimiter:
    """
    有问题的令牌桶限流算法实现
    
    问题:
    1. 没有考虑时间流逝，令牌不会自动生成
    2. 实现逻辑错误，可能导致限流不准确
    """
    
    def __init__(self, rate, capacity):
        self.rate = rate
        self.capacity = capacity
        self.tokens = capacity
    
    def allow_request(self):
        # 错误：没有考虑时间流逝，令牌不会自动生成
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        else:
            return False


# 示例运行
if __name__ == "__main__":
    print("=== 令牌桶限流算法示例 ===")
    
    # 创建令牌桶限流实例
    limiter = TokenBucketRateLimiter(rate=5, capacity=10)  # 每秒生成5个令牌，桶容量10
    
    print("测试令牌桶限流:")
    print("令牌生成速率: 5个/秒, 桶容量: 10")
    
    # 测试突发流量
    print("\n测试突发流量:")
    for i in range(12):
        allowed = limiter.allow_request()
        print(f"请求 {i+1}: {'允许' if allowed else '拒绝'}")
        time.sleep(0.1)  # 等待100毫秒
    
    # 等待令牌生成
    print("\n等待2秒，让令牌桶填满...")
    time.sleep(2)
    
    # 测试稳定流量
    print("\n测试稳定流量:")
    for i in range(15):
        allowed = limiter.allow_request()
        print(f"请求 {i+1}: {'允许' if allowed else '拒绝'}")
        time.sleep(0.2)  # 等待200毫秒，相当于每秒5个请求
    
    # 示例：API网关中的应用
    print("\n=== API网关中的应用示例 ===")
    
    # 模拟API请求
    def simulate_api_request(user_id):
        # 为每个用户创建一个限流实例
        if user_id not in limiters:
            # 每个用户每分钟100个请求，桶容量200
            limiters[user_id] = TokenBucketRateLimiter(rate=100/60, capacity=200)
        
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
            print(f"\n用户令牌统计:")
            for user in limiters:
                print(f"用户 {user}: {limiters[user].get_current_tokens():.2f} 个令牌")
        time.sleep(0.1)


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    
    # 测试不同令牌生成速率的性能
    rates = [100, 1000, 10000]
    capacity = 1000
    
    for rate in rates:
        print(f"\n测试令牌生成速率为 {rate} 个/秒的性能:")
        
        limiter = TokenBucketRateLimiter(rate=rate, capacity=capacity)
        
        # 测试允许请求的性能
        start_time = time.time()
        count = 0
        while count < capacity:
            if limiter.allow_request():
                count += 1
        allow_time = time.time() - start_time
        print(f"处理 {capacity} 个允许的请求耗时: {allow_time:.4f} 秒")
        
        # 测试拒绝请求的性能
        start_time = time.time()
        count = 0
        while count < 1000:
            limiter.allow_request()
            count += 1
        deny_time = time.time() - start_time
        print(f"处理 1000 个拒绝的请求耗时: {deny_time:.4f} 秒")


# 架构视角总结
"""
令牌桶限流算法在系统架构中的应用：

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
- 令牌生成速率：根据系统处理能力设置合理的速率
- 桶容量：根据突发流量需求设置合适的桶容量
- 时间精度：在高并发场景下需要考虑时间精度
- 性能优化：在高并发场景下需要优化算法性能
- 分布式部署：在分布式环境中需要考虑如何同步令牌桶状态
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是令牌桶限流算法？它的工作原理是什么？
2. 令牌桶限流算法与固定窗口限流算法的区别是什么？
3. 令牌桶限流算法如何处理突发流量？
4. 如何实现令牌桶限流算法？
5. 令牌桶限流算法的时间复杂度和空间复杂度是多少？
6. 如何在分布式环境中实现令牌桶限流？
7. 令牌桶限流算法在系统设计中的应用场景有哪些？
8. 如何选择合适的令牌生成速率和桶容量？
9. 如何优化令牌桶限流算法的性能？
10. 令牌桶限流算法的优缺点是什么？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习漏桶限流算法，它可以平滑流量并控制输出速率
2. 研究如何在分布式系统中实现限流
3. 了解Redis在限流中的应用
4. 研究限流算法在微服务架构中的最佳实践
5. 学习如何根据系统负载动态调整限流参数
6. 了解限流算法在实时监控系统中的应用
7. 学习如何结合多种限流算法来优化系统性能
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
