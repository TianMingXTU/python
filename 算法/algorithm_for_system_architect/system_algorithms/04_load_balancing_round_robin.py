"""
文件名: 04_load_balancing_round_robin.py
主题: 轮询负载均衡算法（Round Robin Load Balancing）

学习目标:
1. 理解轮询负载均衡算法的工作原理
2. 掌握轮询负载均衡算法的实现方法
3. 理解轮询负载均衡算法在系统设计中的应用

核心概念详解:
- 轮询负载均衡：按照顺序依次将请求分配给后端服务器
- 服务器列表：存储后端服务器的列表
- 当前索引：记录下一个要分配的服务器索引
- 权重：服务器的权重，用于加权轮询

相关概念:
- 负载均衡：将请求分发到多个服务器，以提高系统的可用性和性能
- 高可用性：系统在部分组件失效时仍能正常运行的能力
- 扩展性：系统处理增长负载的能力
- 健康检查：检测服务器是否可用的机制

复杂度分析:
- 时间复杂度：O(1)，每次分配操作都是常数时间
- 空间复杂度：O(n)，需要存储服务器列表
- 最坏情况：与平均情况相同，均为O(1)

工程意义:
- 在Web服务器集群中分发请求
- 在微服务架构中平衡服务实例的负载
- 在数据库集群中分发查询请求
- 在缓存集群中平衡缓存访问

架构关联:
- 它如何影响系统性能：平衡负载，提高系统整体吞吐量
- 它如何影响系统扩展性：允许系统通过添加服务器来扩展
- 它如何影响系统稳定性：提高系统的可用性和容错能力

注意:
- 这是教学实现，工业实现可能会包含更多优化
- 与真实工业实现的差异：工业级实现可能会包含健康检查、会话保持等功能
"""

class RoundRobinLoadBalancer:
    """
    轮询负载均衡算法实现
    
    特性:
    - 支持添加和移除服务器
    - 支持轮询分配请求
    - 支持加权轮询
    """
    
    def __init__(self):
        """
        初始化轮询负载均衡器
        """
        self.servers = []  # 服务器列表
        self.current_index = 0  # 当前索引
    
    def add_server(self, server):
        """
        添加服务器
        
        参数:
        - server: 服务器信息
        """
        self.servers.append(server)
    
    def remove_server(self, server):
        """
        移除服务器
        
        参数:
        - server: 服务器信息
        """
        if server in self.servers:
            self.servers.remove(server)
            # 重置当前索引，避免索引越界
            if self.current_index >= len(self.servers):
                self.current_index = 0
    
    def get_next_server(self):
        """
        获取下一个服务器
        
        返回:
        - 服务器信息，如果没有服务器则返回None
        """
        if not self.servers:
            return None
        
        server = self.servers[self.current_index]
        # 更新当前索引
        self.current_index = (self.current_index + 1) % len(self.servers)
        return server


class WeightedRoundRobinLoadBalancer:
    """
    加权轮询负载均衡算法实现
    
    特性:
    - 支持添加和移除服务器
    - 支持加权轮询分配请求
    - 支持设置服务器权重
    """
    
    def __init__(self):
        """
        初始化加权轮询负载均衡器
        """
        self.servers = []  # 服务器列表，每个元素是(服务器信息, 权重)元组
        self.current_index = 0  # 当前索引
        self.current_weight = 0  # 当前权重
        self.max_weight = 0  # 最大权重
        self.gcd_weight = 0  # 所有权重的最大公约数
    
    def _gcd(self, a, b):
        """
        计算最大公约数
        
        参数:
        - a: 第一个数
        - b: 第二个数
        
        返回:
        - 最大公约数
        """
        while b:
            a, b = b, a % b
        return a
    
    def _calculate_gcd(self):
        """
        计算所有权重的最大公约数
        """
        if not self.servers:
            self.gcd_weight = 0
            return
        
        gcd = self.servers[0][1]
        for _, weight in self.servers[1:]:
            gcd = self._gcd(gcd, weight)
        self.gcd_weight = gcd
    
    def _calculate_max_weight(self):
        """
        计算最大权重
        """
        if not self.servers:
            self.max_weight = 0
            return
        
        self.max_weight = max(weight for _, weight in self.servers)
    
    def add_server(self, server, weight=1):
        """
        添加服务器
        
        参数:
        - server: 服务器信息
        - weight: 服务器权重，默认为1
        """
        self.servers.append((server, weight))
        self._calculate_max_weight()
        self._calculate_gcd()
    
    def remove_server(self, server):
        """
        移除服务器
        
        参数:
        - server: 服务器信息
        """
        for i, (s, _) in enumerate(self.servers):
            if s == server:
                self.servers.pop(i)
                self._calculate_max_weight()
                self._calculate_gcd()
                # 重置当前索引和权重
                self.current_index = 0
                self.current_weight = 0
                break
    
    def get_next_server(self):
        """
        获取下一个服务器
        
        返回:
        - 服务器信息，如果没有服务器则返回None
        """
        if not self.servers:
            return None
        
        while True:
            self.current_index = (self.current_index + 1) % len(self.servers)
            if self.current_index == 0:
                self.current_weight -= self.gcd_weight
                if self.current_weight <= 0:
                    self.current_weight = self.max_weight
                    if self.current_weight == 0:
                        return None
            
            server, weight = self.servers[self.current_index]
            if weight >= self.current_weight:
                return server


# 错误示例
class BuggyRoundRobinLoadBalancer:
    """
    有问题的轮询负载均衡算法实现
    
    问题:
    1. 没有处理服务器列表为空的情况
    2. 没有处理服务器列表变化时的索引问题
    3. 实现逻辑错误
    """
    
    def __init__(self):
        self.servers = []
        self.current_index = 0
    
    def add_server(self, server):
        self.servers.append(server)
    
    def get_next_server(self):
        # 错误：没有处理服务器列表为空的情况
        server = self.servers[self.current_index]
        # 错误：没有处理索引越界问题
        self.current_index += 1
        return server


# 示例运行
if __name__ == "__main__":
    print("=== 轮询负载均衡算法示例 ===")
    
    # 创建轮询负载均衡器
    rr_lb = RoundRobinLoadBalancer()
    
    # 添加服务器
    servers = ["server1", "server2", "server3", "server4"]
    for server in servers:
        rr_lb.add_server(server)
    
    print("测试轮询负载均衡:")
    print(f"服务器列表: {servers}")
    
    # 测试轮询分配
    print("\n轮询分配结果:")
    for i in range(10):
        server = rr_lb.get_next_server()
        print(f"请求 {i+1}: {server}")
    
    # 移除服务器
    print("\n移除服务器 'server2':")
    rr_lb.remove_server("server2")
    
    # 测试移除后的轮询分配
    print("\n移除后的轮询分配结果:")
    for i in range(10):
        server = rr_lb.get_next_server()
        print(f"请求 {i+1}: {server}")
    
    # 测试加权轮询
    print("\n=== 加权轮询负载均衡算法示例 ===")
    
    # 创建加权轮询负载均衡器
    wrr_lb = WeightedRoundRobinLoadBalancer()
    
    # 添加服务器，设置不同的权重
    wrr_lb.add_server("server1", 5)  # 权重5
    wrr_lb.add_server("server2", 3)  # 权重3
    wrr_lb.add_server("server3", 2)  # 权重2
    
    print("测试加权轮询负载均衡:")
    print("服务器列表: server1(5), server2(3), server3(2)")
    
    # 测试加权轮询分配
    print("\n加权轮询分配结果:")
    server_counts = {"server1": 0, "server2": 0, "server3": 0}
    for i in range(20):
        server = wrr_lb.get_next_server()
        server_counts[server] += 1
        print(f"请求 {i+1}: {server}")
    
    print("\n服务器分配统计:")
    for server, count in server_counts.items():
        print(f"{server}: {count} 次")


# 性能分析
def performance_test():
    """
    性能测试函数
    """
    import time
    
    # 测试不同服务器数量的性能
    server_counts = [10, 100, 1000]
    
    for count in server_counts:
        print(f"\n测试 {count} 个服务器的性能:")
        
        # 测试轮询负载均衡
        rr_lb = RoundRobinLoadBalancer()
        for i in range(count):
            rr_lb.add_server(f"server{i}")
        
        start_time = time.time()
        for i in range(100000):
            rr_lb.get_next_server()
        rr_time = time.time() - start_time
        print(f"轮询负载均衡耗时: {rr_time:.4f} 秒")
        
        # 测试加权轮询负载均衡
        wrr_lb = WeightedRoundRobinLoadBalancer()
        for i in range(count):
            wrr_lb.add_server(f"server{i}", i % 5 + 1)
        
        start_time = time.time()
        for i in range(100000):
            wrr_lb.get_next_server()
        wrr_time = time.time() - start_time
        print(f"加权轮询负载均衡耗时: {wrr_time:.4f} 秒")


# 架构视角总结
"""
轮询负载均衡算法在系统架构中的应用：

1. Web服务器集群：
   - 分发HTTP请求到多个Web服务器
   - 提高系统的处理能力和可用性
   - 实现水平扩展

2. 微服务架构：
   - 平衡服务实例的负载
   - 提高服务的可用性和可靠性
   - 支持服务实例的动态扩缩容

3. 数据库集群：
   - 分发查询请求到多个数据库实例
   - 提高数据库的处理能力
   - 实现读写分离

4. 缓存集群：
   - 平衡缓存访问请求
   - 提高缓存的命中率
   - 实现缓存的高可用性

5. 消息队列：
   - 平衡消息消费者的负载
   - 提高消息处理的吞吐量
   - 实现消息的可靠传递

设计考虑因素：
- 服务器健康检查：定期检查服务器是否可用
- 会话保持：确保同一用户的请求分配到同一服务器
- 动态扩缩容：支持服务器的动态添加和移除
- 权重设置：根据服务器的性能设置不同的权重
- 监控和告警：监控负载均衡器的状态和服务器的负载
"""

# 面试问法
"""
面试中可能的问题：

1. 什么是轮询负载均衡算法？它的工作原理是什么？
2. 轮询负载均衡算法与加权轮询负载均衡算法的区别是什么？
3. 如何处理服务器故障？
4. 如何实现会话保持？
5. 轮询负载均衡算法的时间复杂度和空间复杂度是多少？
6. 如何在分布式环境中实现负载均衡？
7. 轮询负载均衡算法在系统设计中的应用场景有哪些？
8. 如何优化轮询负载均衡算法的性能？
9. 轮询负载均衡算法的优缺点是什么？
10. 如何选择合适的负载均衡算法？
"""

# 延伸学习建议
"""
延伸学习建议：

1. 学习最小连接数负载均衡算法，它根据服务器的当前连接数来分配请求
2. 了解IP哈希负载均衡算法，它根据客户端IP来分配请求
3. 研究一致性哈希负载均衡算法，它可以减少服务器变化时的缓存失效
4. 学习如何在Kubernetes等容器编排系统中实现负载均衡
5. 了解负载均衡器的健康检查机制
6. 研究负载均衡器在微服务架构中的最佳实践
7. 学习如何监控和优化负载均衡器的性能
"""

# 运行性能测试
if __name__ == "__main__":
    performance_test()
