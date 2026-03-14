"""
文件名: 01_error_handling.py
主题: 错误处理

学习目标:
1. 理解错误处理的重要性
2. 理解错误分类
3. 理解业务错误和系统错误的区别
4. 理解异常捕获和异常传播
5. 理解统一错误模型
6. 理解边界层错误处理

核心概念详解:
- 错误处理：识别、处理和报告错误的过程
- 错误分类：将错误分为不同的类别，如业务错误和系统错误
- 业务错误：与业务逻辑相关的错误，如参数验证失败、资源不存在等
- 系统错误：与系统基础设施相关的错误，如数据库连接失败、网络错误等
- 异常捕获：捕获和处理异常的过程
- 异常传播：异常在调用栈中向上传播的过程
- 统一错误模型：统一处理和表示错误的方式
- 边界层错误处理：在系统边界处处理错误，如API接口、外部服务调用等

相关概念:
- 异常：程序执行过程中发生的错误
- 错误码：用于标识错误类型的代码
- 错误消息：描述错误的消息
- 错误堆栈：错误发生时的调用栈信息
- 错误日志：记录错误信息的日志
- 容错：系统在遇到错误时的处理能力

工程意义:
- 良好的错误处理可以提高系统的可靠性和可维护性
- 合理的错误分类可以帮助快速定位和解决问题
- 统一的错误模型可以提供一致的错误处理体验
- 边界层错误处理可以保护系统内部逻辑，提供友好的错误响应
- 错误处理可以提高系统的容错能力，减少系统崩溃的可能性

架构关联:
- 错误处理是系统架构的重要组成部分
- 微服务架构中，错误处理需要考虑服务间的错误传播
- API设计中，错误处理是API契约的重要部分
- 分布式系统中，错误处理需要考虑网络分区、超时等情况

阅读建议:
- 看代码时重点关注错误处理的实现方式和最佳实践
- 运行代码时观察不同错误场景的处理结果
- 思考如何在实际项目中设计和实现错误处理系统
"""

# 错误处理示例

# 1. 错误分类
# 错误可以分为业务错误和系统错误两大类

class BusinessError(Exception):
    """业务错误基类"""
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(message)

class SystemError(Exception):
    """系统错误基类"""
    def __init__(self, code, message, cause=None):
        self.code = code
        self.message = message
        self.cause = cause
        super().__init__(message)

# 具体业务错误
class ValidationError(BusinessError):
    """参数验证错误"""
    def __init__(self, message):
        super().__init__("VALIDATION_ERROR", message)

class NotFoundError(BusinessError):
    """资源不存在错误"""
    def __init__(self, message):
        super().__init__("NOT_FOUND", message)

class UnauthorizedError(BusinessError):
    """未授权错误"""
    def __init__(self, message):
        super().__init__("UNAUTHORIZED", message)

# 具体系统错误
class DatabaseError(SystemError):
    """数据库错误"""
    def __init__(self, message, cause=None):
        super().__init__("DATABASE_ERROR", message, cause)

class NetworkError(SystemError):
    """网络错误"""
    def __init__(self, message, cause=None):
        super().__init__("NETWORK_ERROR", message, cause)

class ServiceError(SystemError):
    """服务错误"""
    def __init__(self, message, cause=None):
        super().__init__("SERVICE_ERROR", message, cause)

# 2. 异常捕获和异常传播
# 异常捕获是处理异常的过程，异常传播是异常在调用栈中向上传播的过程

def process_user(user_id):
    """处理用户"""
    if not user_id:
        raise ValidationError("用户ID不能为空")
    
    try:
        user = get_user_from_database(user_id)
        if not user:
            raise NotFoundError(f"用户 {user_id} 不存在")
        return user
    except DatabaseError as e:
        # 捕获数据库错误并重新抛出为服务错误
        raise ServiceError("处理用户失败", e)

def get_user_from_database(user_id):
    """从数据库获取用户"""
    # 模拟数据库错误
    if user_id == 999:
        raise DatabaseError("数据库连接失败")
    elif user_id == 1:
        return {"id": 1, "name": "张三", "email": "zhangsan@example.com"}
    else:
        return None

# 3. 统一错误模型
# 统一错误模型用于统一处理和表示错误

class ErrorResponse:
    """统一错误响应"""
    def __init__(self, code, message, details=None):
        self.code = code
        self.message = message
        self.details = details
    
    def to_dict(self):
        """转换为字典"""
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details
            }
        }

def handle_error(error):
    """处理错误
    
    Args:
        error: 错误对象
    
    Returns:
        错误响应
    """
    if isinstance(error, BusinessError):
        return ErrorResponse(error.code, error.message)
    elif isinstance(error, SystemError):
        # 系统错误不暴露详细信息给客户端
        return ErrorResponse(error.code, "系统内部错误")
    else:
        # 未知错误
        return ErrorResponse("UNKNOWN_ERROR", "未知错误")

# 4. 边界层错误处理
# 边界层错误处理是在系统边界处处理错误，如API接口、外部服务调用等

class APIHandler:
    """API处理器"""
    def handle_request(self, user_id):
        """处理API请求"""
        try:
            user = process_user(user_id)
            return {"success": True, "data": user}
        except Exception as e:
            error_response = handle_error(e)
            return {"success": False, **error_response.to_dict()}

# 5. 错误处理最佳实践
# 1. 明确错误分类
# 2. 使用自定义异常
# 3. 合理捕获和传播异常
# 4. 提供统一的错误响应
# 5. 记录错误日志
# 6. 避免吞异常
# 7. 提供有意义的错误信息

# 6. 常见错误与反例

# 错误示例1：吞异常
try:
    # 业务逻辑
    pass
except Exception:
    # 问题：吞掉异常，没有任何处理
    pass

# 错误示例2：过度捕获
try:
    # 业务逻辑
    pass
except Exception as e:
    # 问题：捕获所有异常，无法区分错误类型
    print(f"发生错误: {e}")

# 错误示例3：不记录错误日志
try:
    # 业务逻辑
    pass
except Exception as e:
    # 问题：没有记录错误日志，难以排障
    raise

# 错误示例4：暴露内部错误详情给客户端
def bad_api_handler():
    try:
        # 业务逻辑
        pass
    except Exception as e:
        # 问题：暴露内部错误详情给客户端，安全风险
        return {"error": str(e)}

# 正确示例
def good_api_handler():
    try:
        # 业务逻辑
        pass
    except BusinessError as e:
        # 记录错误日志
        import logging
        logging.error(f"业务错误: {e}")
        # 返回业务错误信息
        return {"error": {"code": e.code, "message": e.message}}
    except SystemError as e:
        # 记录错误日志，包括原因
        import logging
        logging.error(f"系统错误: {e}", exc_info=e.cause)
        # 返回通用错误信息
        return {"error": {"code": e.code, "message": "系统内部错误"}}
    except Exception as e:
        # 记录错误日志
        import logging
        logging.error(f"未知错误: {e}", exc_info=True)
        # 返回通用错误信息
        return {"error": {"code": "UNKNOWN_ERROR", "message": "未知错误"}}

# 7. 错误处理与日志
# 错误处理应该与日志系统结合，记录错误信息便于排障

def process_with_logging(user_id):
    """带日志的处理函数"""
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        logger.info(f"开始处理用户: {user_id}")
        user = process_user(user_id)
        logger.info(f"处理用户成功: {user}")
        return user
    except BusinessError as e:
        logger.warning(f"业务错误: {e.code} - {e.message}")
        raise
    except SystemError as e:
        logger.error(f"系统错误: {e.code} - {e.message}", exc_info=e.cause)
        raise
    except Exception as e:
        logger.error(f"未知错误: {e}", exc_info=True)
        raise

# 8. 错误处理与重试机制
# 对于某些临时错误，可以实现重试机制

def process_with_retry(user_id, max_retries=3):
    """带重试的处理函数"""
    import logging
    import time
    logger = logging.getLogger(__name__)
    
    retries = 0
    while retries < max_retries:
        try:
            return process_user(user_id)
        except NetworkError as e:
            retries += 1
            if retries < max_retries:
                logger.warning(f"网络错误，重试 {retries}/{max_retries}")
                time.sleep(1)  # 等待1秒后重试
            else:
                logger.error(f"网络错误，达到最大重试次数")
                raise
        except Exception as e:
            # 其他错误不重试
            raise

# 运行示例
if __name__ == "__main__":
    print("=== 错误处理示例 ===")
    
    # 1. 业务错误示例
    print("\n1. 业务错误示例:")
    api_handler = APIHandler()
    print(f"处理不存在的用户: {api_handler.handle_request(2)}")
    print(f"处理空用户ID: {api_handler.handle_request(None)}")
    
    # 2. 系统错误示例
    print("\n2. 系统错误示例:")
    print(f"处理数据库错误: {api_handler.handle_request(999)}")
    
    # 3. 正确处理示例
    print("\n3. 正确处理示例:")
    print(f"处理存在的用户: {api_handler.handle_request(1)}")
    
    # 4. 带日志的处理示例
    print("\n4. 带日志的处理示例:")
    try:
        process_with_logging(2)
    except Exception as e:
        pass
    
    # 5. 带重试的处理示例
    print("\n5. 带重试的处理示例:")
    try:
        process_with_retry(999)
    except Exception as e:
        pass

# 常见误区说明
# 1. 吞异常：捕获异常后不做任何处理，导致错误被隐藏
# 2. 过度捕获：捕获所有异常，无法区分错误类型
# 3. 不记录错误日志：没有记录错误信息，难以排障
# 4. 暴露内部错误详情：将内部错误详情暴露给客户端，安全风险
# 5. 错误处理不一致：不同地方的错误处理方式不一致，用户体验差
# 6. 缺乏错误分类：没有对错误进行分类，难以针对性处理
# 7. 异常传播不当：异常传播过程中丢失了原始错误信息

# 面试问法
# 1. 什么是错误处理？它在软件工程中的作用是什么？
# 2. 如何分类错误？业务错误和系统错误有什么区别？
# 3. 如何实现统一的错误处理机制？
# 4. 如何在边界层处理错误？
# 5. 什么是异常捕获和异常传播？
# 6. 错误处理的最佳实践有哪些？
# 7. 如何避免吞异常？

# 总结
# 错误处理是软件工程中的重要组成部分，它可以提高系统的可靠性和可维护性。
# 错误可以分为业务错误和系统错误两大类，业务错误与业务逻辑相关，系统错误与系统基础设施相关。
# 异常捕获是处理异常的过程，异常传播是异常在调用栈中向上传播的过程。
# 统一错误模型用于统一处理和表示错误，提供一致的错误处理体验。
# 边界层错误处理是在系统边界处处理错误，如API接口、外部服务调用等。
# 错误处理应该与日志系统结合，记录错误信息便于排障。
# 对于某些临时错误，可以实现重试机制。
# 良好的错误处理可以提高系统的容错能力，减少系统崩溃的可能性，提供更好的用户体验。

# 延伸学习建议
# 1. 学习异常处理的最佳实践，如try-except-finally的使用
# 2. 学习如何设计错误码体系，便于错误的识别和处理
# 3. 学习如何在分布式系统中处理错误，如服务间的错误传播
# 4. 学习如何实现错误监控和告警，及时发现和处理错误
# 5. 学习如何设计容错机制，提高系统的可靠性
# 6. 学习如何在API设计中定义错误响应格式
# 7. 参与大型项目，实践错误处理的最佳实践