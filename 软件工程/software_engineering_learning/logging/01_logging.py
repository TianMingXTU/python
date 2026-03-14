"""
文件名: 01_logging.py
主题: 日志系统

学习目标:
1. 理解日志系统的重要性
2. 理解logging模块的使用方法
3. 理解日志级别的含义和使用场景
4. 理解结构化日志的概念和优势
5. 理解请求链路中的日志思路
6. 理解错误日志与业务日志的区别

核心概念详解:
- 日志：记录系统运行过程中的信息、警告和错误
- logging：Python标准库中的日志模块
- 日志级别：用于区分日志的重要程度，如DEBUG、INFO、WARNING、ERROR、CRITICAL
- 结构化日志：使用结构化格式（如JSON）记录日志，便于机器处理和分析
- 请求链路：一个请求从开始到结束的完整处理过程
- 错误日志：记录系统错误和异常信息
- 业务日志：记录业务操作和状态变化

相关概念:
- 可观测性：系统可被观察和理解的程度，包括日志、指标和追踪
- 调试：查找和修复代码中的问题
- 排障：排除系统运行中的故障
- 审计：记录系统操作，用于安全和合规性检查
- 日志聚合：收集和集中管理来自多个来源的日志
- 日志分析：对日志进行分析，提取有价值的信息

工程意义:
- 日志是系统可观测性的重要组成部分，便于调试和排障
- 合理的日志设计可以提高系统的可维护性和可靠性
- 结构化日志便于机器处理和分析，提高日志的价值
- 良好的日志实践可以帮助快速定位和解决问题
- 日志可以作为系统运行的历史记录，用于审计和分析

架构关联:
- 日志系统是系统架构的重要组成部分
- 分布式系统中，日志的收集和分析尤为重要
- 微服务架构中，请求链路追踪依赖于日志
- 云原生环境中，日志管理是基础设施的重要部分

阅读建议:
- 看代码时重点关注日志的配置和使用方法
- 运行代码时观察不同日志级别的输出
- 思考如何在实际项目中设计和实现日志系统
"""

# 日志系统示例

# 1. 基本日志配置
# logging模块是Python标准库中用于日志记录的模块

import logging
import sys
import json
from datetime import datetime

# 配置基本日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),  # 输出到控制台
        logging.FileHandler('app.log')     # 输出到文件
    ]
)

# 创建日志记录器
logger = logging.getLogger(__name__)

# 2. 日志级别
# 日志级别从低到高依次为：DEBUG、INFO、WARNING、ERROR、CRITICAL

def log_levels_example():
    """日志级别示例"""
    # DEBUG：详细的调试信息，通常只在开发和调试时使用
    logger.debug("这是一条DEBUG级别的日志")
    
    # INFO：一般信息，记录系统正常运行的状态
    logger.info("这是一条INFO级别的日志")
    
    # WARNING：警告信息，系统可能出现问题，但仍能正常运行
    logger.warning("这是一条WARNING级别的日志")
    
    # ERROR：错误信息，系统出现错误，但仍能继续运行
    logger.error("这是一条ERROR级别的日志")
    
    # CRITICAL：严重错误，系统可能无法继续运行
    logger.critical("这是一条CRITICAL级别的日志")

# 3. 结构化日志
# 结构化日志使用结构化格式（如JSON）记录日志，便于机器处理和分析

def structured_logging_example():
    """结构化日志示例"""
    # 传统日志
    logger.info("用户登录成功，用户ID: 123, 用户名: 张三")
    
    # 结构化日志
    log_data = {
        "timestamp": datetime.now().isoformat(),
        "level": "INFO",
        "message": "用户登录成功",
        "user_id": 123,
        "username": "张三",
        "ip": "192.168.1.1",
        "user_agent": "Mozilla/5.0"
    }
    logger.info(json.dumps(log_data))

# 4. 请求链路中的日志
# 请求链路日志用于跟踪一个请求从开始到结束的完整处理过程

class RequestContext:
    """请求上下文"""
    def __init__(self, request_id):
        self.request_id = request_id
        self.start_time = datetime.now()
    
    def get_duration(self):
        """获取请求处理时间"""
        return (datetime.now() - self.start_time).total_seconds()

def process_request(request_id, user_id, action):
    """处理请求"""
    # 创建请求上下文
    context = RequestContext(request_id)
    
    # 请求开始日志
    logger.info(json.dumps({
        "request_id": request_id,
        "event": "request_start",
        "user_id": user_id,
        "action": action,
        "timestamp": datetime.now().isoformat()
    }))
    
    try:
        # 模拟业务处理
        logger.info(json.dumps({
            "request_id": request_id,
            "event": "processing",
            "user_id": user_id,
            "action": action,
            "timestamp": datetime.now().isoformat()
        }))
        
        # 模拟处理时间
        import time
        time.sleep(0.1)
        
        # 请求成功日志
        logger.info(json.dumps({
            "request_id": request_id,
            "event": "request_success",
            "user_id": user_id,
            "action": action,
            "duration": context.get_duration(),
            "timestamp": datetime.now().isoformat()
        }))
        
        return "成功"
    except Exception as e:
        # 请求失败日志
        logger.error(json.dumps({
            "request_id": request_id,
            "event": "request_failure",
            "user_id": user_id,
            "action": action,
            "error": str(e),
            "duration": context.get_duration(),
            "timestamp": datetime.now().isoformat()
        }))
        raise

# 5. 错误日志与业务日志
# 错误日志：记录系统错误和异常信息
# 业务日志：记录业务操作和状态变化

def error_and_business_logs_example():
    """错误日志与业务日志示例"""
    # 业务日志：记录业务操作
    def process_order(order_id, user_id, amount):
        """处理订单"""
        # 业务日志：记录订单处理开始
        logger.info(json.dumps({
            "event": "order_processing",
            "order_id": order_id,
            "user_id": user_id,
            "amount": amount,
            "timestamp": datetime.now().isoformat()
        }))
        
        try:
            # 模拟订单处理
            if amount <= 0:
                raise ValueError("订单金额必须大于0")
            
            # 业务日志：记录订单处理成功
            logger.info(json.dumps({
                "event": "order_success",
                "order_id": order_id,
                "user_id": user_id,
                "amount": amount,
                "timestamp": datetime.now().isoformat()
            }))
            
            return "订单处理成功"
        except Exception as e:
            # 错误日志：记录异常信息
            logger.error(json.dumps({
                "event": "order_failure",
                "order_id": order_id,
                "user_id": user_id,
                "amount": amount,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }))
            raise
    
    # 测试正常情况
    try:
        process_order(1, 123, 100)
    except Exception as e:
        print(f"错误: {e}")
    
    # 测试异常情况
    try:
        process_order(2, 123, -100)
    except Exception as e:
        print(f"错误: {e}")

# 6. 日志配置最佳实践
# 1. 为不同模块创建不同的日志记录器
# 2. 合理设置日志级别
# 3. 使用结构化日志
# 4. 包含足够的上下文信息
# 5. 避免记录敏感信息
# 6. 配置适当的日志轮转

def create_module_logger(module_name):
    """创建模块日志记录器"""
    logger = logging.getLogger(module_name)
    logger.setLevel(logging.INFO)
    
    # 添加控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # 添加文件处理器
    file_handler = logging.FileHandler(f'{module_name}.log')
    file_handler.setLevel(logging.INFO)
    file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    return logger

# 7. 日志在可观测性中的作用
# 日志是可观测性的三大支柱之一（另外两个是指标和追踪）
# 日志可以帮助：
# 1. 调试和排障
# 2. 性能分析
# 3. 安全审计
# 4. 业务分析

# 8. 常见错误与反例

# 错误示例1：使用print而不是logging
print("用户登录成功")  # 问题：无法控制输出级别，难以管理

# 错误示例2：日志级别使用不当
logger.info("数据库连接失败")  # 问题：应该使用error级别

# 错误示例3：日志信息不完整
logger.error("发生错误")  # 问题：没有提供足够的上下文信息

# 错误示例4：记录敏感信息
logger.info(f"用户密码: {password}")  # 问题：安全风险

# 错误示例5：日志格式不一致
logger.info("处理订单: " + str(order_id))  # 问题：格式不一致，难以分析

# 正确示例
logger.error(json.dumps({
    "event": "database_error",
    "error": "连接失败",
    "host": "localhost",
    "port": 3306,
    "timestamp": datetime.now().isoformat()
}))

# 运行示例
if __name__ == "__main__":
    print("=== 日志系统示例 ===")
    
    # 1. 日志级别示例
    print("\n1. 日志级别示例:")
    log_levels_example()
    
    # 2. 结构化日志示例
    print("\n2. 结构化日志示例:")
    structured_logging_example()
    
    # 3. 请求链路日志示例
    print("\n3. 请求链路日志示例:")
    try:
        process_request("req-123", 123, "login")
    except Exception as e:
        print(f"错误: {e}")
    
    # 4. 错误日志与业务日志示例
    print("\n4. 错误日志与业务日志示例:")
    error_and_business_logs_example()
    
    # 5. 模块日志示例
    print("\n5. 模块日志示例:")
    module_logger = create_module_logger("user_service")
    module_logger.info("用户服务启动")

# 常见误区说明
# 1. 使用print而不是logging：print无法控制输出级别，难以管理
# 2. 日志级别使用不当：如用INFO级别记录错误信息
# 3. 日志信息不完整：没有提供足够的上下文信息
# 4. 记录敏感信息：如密码、令牌等
# 5. 日志格式不一致：格式混乱，难以分析
# 6. 日志过多或过少：过多影响性能，过少无法排障
# 7. 没有使用结构化日志：难以机器处理和分析

# 面试问法
# 1. 什么是日志系统？它在软件工程中的作用是什么？
# 2. Python中的logging模块有哪些日志级别？它们的使用场景是什么？
# 3. 什么是结构化日志？它有什么优势？
# 4. 如何在分布式系统中实现请求链路追踪？
# 5. 错误日志和业务日志有什么区别？
# 6. 如何设计一个良好的日志系统？
# 7. 日志在可观测性中的作用是什么？

# 总结
# 日志系统是软件工程中的重要组成部分，它可以帮助我们了解系统的运行状态，快速定位和解决问题。
# logging模块是Python中用于日志记录的标准库，它提供了灵活的日志配置和管理功能。
# 日志级别用于区分日志的重要程度，合理使用日志级别可以提高日志的价值。
# 结构化日志使用结构化格式记录日志，便于机器处理和分析。
# 请求链路日志用于跟踪一个请求从开始到结束的完整处理过程，在分布式系统中尤为重要。
# 错误日志和业务日志有不同的用途，应该分别处理。
# 合理的日志设计和实践可以提高系统的可观测性、可维护性和可靠性。

# 延伸学习建议
# 1. 学习ELK Stack（Elasticsearch, Logstash, Kibana），用于日志收集和分析
# 2. 学习Prometheus和Grafana，用于监控和可视化
# 3. 学习OpenTelemetry，用于分布式追踪
# 4. 学习日志轮转和管理策略，避免日志文件过大
# 5. 学习在容器化环境中管理日志
# 6. 学习如何设置日志告警，及时发现系统问题
# 7. 参与大型项目，实践日志系统的设计和实现