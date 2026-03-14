"""
文件名: 01_api_design.py
主题: API设计原则与实践

学习目标:
1. 理解API设计的核心原则
2. 掌握REST API的设计规范
3. 理解API作为系统边界契约的重要性
4. 掌握错误处理和状态码设计

核心概念详解:
- API (Application Programming Interface): 应用程序编程接口，是不同系统之间交互的桥梁
- REST (Representational State Transfer): 一种软件架构风格，用于设计网络应用接口
- 幂等性: 多次调用同一操作产生相同结果的特性
- 状态码: HTTP协议中用于表示请求处理结果的数字代码
- API版本管理: 确保API变更不破坏现有客户端的机制

相关概念:
- 微服务架构: 服务间通过API进行通信
- 接口契约: API定义了服务间的交互规则
- 文档化: API需要清晰的文档说明
- 安全认证: API访问需要适当的安全措施

工程意义:
- API是系统的外部接口，直接影响用户体验
- 良好的API设计可以降低集成成本
- 规范的API可以提高系统的可维护性和可扩展性
- 合理的错误处理可以提升系统的可靠性

架构关联:
- API设计影响系统的边界定义
- API版本管理影响系统的演进策略
- 错误处理机制影响系统的稳定性
- 幂等性设计影响系统的可靠性

阅读建议:
- 重点理解REST API的设计原则
- 关注状态码和错误处理的设计
- 思考API如何作为系统边界契约
- 理解幂等性在分布式系统中的重要性
"""

# API设计原则与实践

## 基础示例: 简单REST API设计

### 错误示例: 糟糕的API设计

```python
def bad_api_design():
    """糟糕的API设计示例"""
    # 问题1: 路由设计不规范，没有遵循REST风格
    # 例如: 使用动词而非名词
    # GET /get_user?id=1  # 不好的设计
    
    # 问题2: 状态码使用不当
    # 例如: 所有错误都返回200，在响应体中包含错误信息
    # {"status": "error", "message": "User not found"}  # 不好的设计
    
    # 问题3: 响应格式不一致
    # 成功时返回用户对象，失败时返回错误消息
    # 没有统一的响应结构
    
    # 问题4: 缺少幂等性考虑
    # 例如: POST /create_user 重复调用会创建多个用户
    
    # 问题5: 没有版本管理
    # API变更直接影响现有客户端
    pass
```

### 改进示例: 规范的REST API设计

```python
from typing import Dict, Any, Optional

class ApiResponse:
    """统一API响应结构"""
    def __init__(self, success: bool, data: Any = None, error: Optional[str] = None):
        self.success = success
        self.data = data
        self.error = error
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "data": self.data,
            "error": self.error
        }

class UserAPI:
    """用户API示例"""
    
    def __init__(self):
        self.users = {1: {"id": 1, "name": "Alice"}, 2: {"id": 2, "name": "Bob"}}
    
    def get_user(self, user_id: int) -> ApiResponse:
        """获取用户信息
        
        路由: GET /api/v1/users/{id}
        状态码: 200 (成功), 404 (用户不存在)
        """
        if user_id in self.users:
            # 成功时返回200状态码和用户数据
            return ApiResponse(True, self.users[user_id])
        else:
            # 资源不存在时返回404
            return ApiResponse(False, error="User not found")
    
    def create_user(self, user_data: Dict[str, Any]) -> ApiResponse:
        """创建用户
        
        路由: POST /api/v1/users
        状态码: 201 (创建成功), 400 (参数错误)
        """
        # 验证参数
        if "name" not in user_data:
            return ApiResponse(False, error="Name is required")
        
        # 生成新用户ID
        new_id = max(self.users.keys()) + 1
        new_user = {"id": new_id, "name": user_data["name"]}
        self.users[new_id] = new_user
        
        # 创建成功返回201状态码
        return ApiResponse(True, new_user)
    
    def update_user(self, user_id: int, user_data: Dict[str, Any]) -> ApiResponse:
        """更新用户信息
        
        路由: PUT /api/v1/users/{id}
        状态码: 200 (成功), 404 (用户不存在), 400 (参数错误)
        
        注意: PUT操作应该是幂等的，多次调用产生相同结果
        """
        if user_id not in self.users:
            return ApiResponse(False, error="User not found")
        
        if "name" not in user_data:
            return ApiResponse(False, error="Name is required")
        
        # 更新用户信息
        self.users[user_id]["name"] = user_data["name"]
        return ApiResponse(True, self.users[user_id])
    
    def delete_user(self, user_id: int) -> ApiResponse:
        """删除用户
        
        路由: DELETE /api/v1/users/{id}
        状态码: 200 (成功), 404 (用户不存在)
        
        注意: DELETE操作应该是幂等的，多次调用产生相同结果
        """
        if user_id not in self.users:
            return ApiResponse(False, error="User not found")
        
        del self.users[user_id]
        return ApiResponse(True, {"message": "User deleted"})
```

## 工程示例: 完整API设计

### 1. 路由设计

```python
class APIRouter:
    """API路由管理器"""
    def __init__(self):
        self.routes = {}
    
    def add_route(self, method: str, path: str, handler):
        """添加路由
        
        示例:
        - GET /api/v1/users
        - POST /api/v1/users
        - GET /api/v1/users/{id}
        - PUT /api/v1/users/{id}
        - DELETE /api/v1/users/{id}
        """
        key = (method.upper(), path)
        self.routes[key] = handler
    
    def get_handler(self, method: str, path: str):
        """获取路由处理函数"""
        key = (method.upper(), path)
        return self.routes.get(key)
```

### 2. 状态码设计

```python
class HTTPStatus:
    """HTTP状态码定义"""
    # 成功
    OK = 200
    CREATED = 201
    NO_CONTENT = 204
    
    # 客户端错误
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    
    # 服务器错误
    INTERNAL_SERVER_ERROR = 500
    SERVICE_UNAVAILABLE = 503
```

### 3. 错误处理

```python
class APIError(Exception):
    """API错误基类"""
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(message)

class BadRequestError(APIError):
    """请求参数错误"""
    def __init__(self, message: str):
        super().__init__(HTTPStatus.BAD_REQUEST, message)

class NotFoundError(APIError):
    """资源不存在"""
    def __init__(self, message: str):
        super().__init__(HTTPStatus.NOT_FOUND, message)

class ServerError(APIError):
    """服务器内部错误"""
    def __init__(self, message: str):
        super().__init__(HTTPStatus.INTERNAL_SERVER_ERROR, message)
```

### 4. API版本管理

```python
class VersionedAPI:
    """版本化API"""
    def __init__(self):
        self.routers = {}
    
    def add_version(self, version: str, router: APIRouter):
        """添加版本路由
        
        示例:
        - v1: /api/v1/...
        - v2: /api/v2/...
        """
        self.routers[version] = router
    
    def get_handler(self, version: str, method: str, path: str):
        """获取指定版本的路由处理函数"""
        if version not in self.routers:
            return None
        return self.routers[version].get_handler(method, path)
```

## 代码行间讲解

1. **统一响应结构**
   - 为什么这样设计: 统一的响应结构使客户端处理更加一致，减少错误处理的复杂度
   - 不这样写会有什么问题: 响应格式不一致会导致客户端代码复杂，难以维护
   - 体现的工程思想: 一致性原则，降低系统复杂度

2. **REST风格路由**
   - 为什么这样设计: REST风格使用名词表示资源，动词通过HTTP方法表示，更加直观和规范
   - 不这样写会有什么问题: 非REST风格的路由设计会导致API语义不清晰，难以理解和维护
   - 体现的工程思想: 标准化设计，提高API的可读性和可维护性

3. **状态码使用**
   - 为什么这样设计: 正确使用HTTP状态码可以清晰地表示请求处理结果，便于客户端处理
   - 不这样写会有什么问题: 状态码使用不当会导致客户端无法正确理解请求结果，增加错误处理的复杂度
   - 体现的工程思想: 语义化设计，提高API的可理解性

4. **幂等性设计**
   - 为什么这样设计: 幂等性确保多次调用同一操作产生相同结果，提高系统的可靠性和可预测性
   - 不这样写会有什么问题: 非幂等操作在网络重试等场景下可能导致意外结果
   - 体现的工程思想: 可靠性设计，提高系统的稳定性

5. **版本管理**
   - 为什么这样设计: 版本管理可以确保API变更不破坏现有客户端，支持系统的平滑演进
   - 不这样写会有什么问题: 没有版本管理的API变更可能导致客户端故障，影响系统的可用性
   - 体现的工程思想: 兼容性设计，确保系统的可演进性

## 常见误区说明

1. **误区1: API设计只关注功能实现**
   - 实际情况: API设计需要考虑语义清晰性、一致性、可扩展性等多个维度
   - 改进建议: 遵循REST原则，使用标准的HTTP方法和状态码，设计一致的响应格式

2. **误区2: 忽略错误处理设计**
   - 实际情况: 良好的错误处理可以提高API的可用性和可维护性
   - 改进建议: 设计统一的错误模型，使用适当的状态码，提供清晰的错误信息

3. **误区3: 不考虑幂等性**
   - 实际情况: 幂等性在分布式系统中非常重要，可以避免重复操作导致的问题
   - 改进建议: 确保PUT和DELETE操作是幂等的，POST操作可以考虑使用唯一标识符

4. **误区4: 缺少版本管理**
   - 实际情况: API变更可能破坏现有客户端，影响系统的稳定性
   - 改进建议: 实现API版本管理，确保向后兼容

## 面试问法

1. **REST API的设计原则有哪些？**
   - 答案要点: 资源导向、HTTP方法语义、状态码使用、无状态设计、缓存支持等

2. **如何设计一个幂等的API？**
   - 答案要点: PUT和DELETE操作应该是幂等的，POST操作可以使用唯一标识符确保幂等性

3. **API版本管理的策略有哪些？**
   - 答案要点: URL路径版本化、请求头版本化、媒体类型版本化等

4. **如何设计API的错误处理机制？**
   - 答案要点: 使用适当的HTTP状态码、统一的错误响应格式、详细的错误信息等

5. **API设计中如何考虑安全性？**
   - 答案要点: 认证、授权、HTTPS、输入验证、速率限制等

## 总结

API设计是软件工程中的重要环节，它不仅关系到系统的可用性和可维护性，还影响到系统的可扩展性和演进能力。良好的API设计应该遵循REST原则，使用标准的HTTP方法和状态码，设计统一的响应格式，考虑幂等性和版本管理等因素。

## 延伸学习建议

1. **学习RESTful API设计的最佳实践**
   - 推荐资源: RESTful API Design Guide
   - 重点关注: HATEOAS原则、资源命名规范、关系设计

2. **学习GraphQL作为REST的替代方案**
   - 了解GraphQL的优势和适用场景
   - 比较REST和GraphQL的设计差异

3. **学习API文档工具**
   - 例如: Swagger/OpenAPI
   - 学习如何自动生成API文档

4. **学习API网关和微服务架构**
   - 了解API网关的作用和设计
   - 学习微服务架构中API的设计和管理

5. **学习API测试工具**
   - 例如: Postman、curl
   - 学习如何编写API测试用例

通过以上学习，你将能够设计出更加规范、可靠、可扩展的API，为系统架构打下坚实的基础。