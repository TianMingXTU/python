"""
文件名: 01_dependency_injection.py
主题: 依赖管理

学习目标:
1. 理解依赖注入的概念和作用
2. 理解控制反转的概念和实现方式
3. 理解构造注入、配置注入等依赖注入方式
4. 理解服务注册和抽象依赖的重要性
5. 理解依赖注入如何提高代码的可测试性和可维护性

核心概念详解:
- 依赖注入：一种设计模式，将对象的依赖关系从对象内部移到外部，由外部容器或框架来管理
- 控制反转：将对象的创建和管理控制权从对象本身转移到外部容器或框架
- 构造注入：通过构造函数注入依赖
- 配置注入：通过配置文件或配置对象注入依赖
- 服务注册：将服务注册到容器中，以便在需要时获取
- 抽象依赖：依赖抽象接口而不是具体实现

相关概念:
- 依赖：一个对象需要另一个对象才能完成其功能
- 耦合：模块之间的依赖程度
- 内聚：模块内部元素的相关程度
- 容器：管理对象生命周期和依赖关系的工具
- 服务：提供特定功能的对象

工程意义:
- 依赖注入可以降低系统的耦合度，提高代码的可测试性和可维护性
- 控制反转可以使代码更加灵活，便于扩展和修改
- 构造注入和配置注入可以使依赖关系更加明确和可管理
- 服务注册可以集中管理服务的生命周期和依赖关系
- 抽象依赖可以使系统更加灵活，便于替换实现

架构关联:
- 依赖注入是现代软件架构的重要组成部分
- 控制反转是依赖注入的核心思想
- 依赖注入容器是实现依赖注入的重要工具
- 抽象依赖是实现依赖倒置原则的重要手段

阅读建议:
- 看代码时重点关注依赖注入的实现方式和效果
- 思考如何将依赖注入应用到实际项目中
- 理解依赖注入与SOLID原则的关系
"""

# 依赖管理示例

# 1. 依赖注入的基本概念
# 依赖注入：一种设计模式，将对象的依赖关系从对象内部移到外部，由外部容器或框架来管理

# 错误的示例：直接在类内部创建依赖
class BadUserService:
    """用户服务类（依赖管理不当）"""
    def __init__(self):
        # 问题：直接在类内部创建依赖，导致耦合度高，难以测试和替换
        self.user_repository = BadUserRepository()
    
    def get_user(self, user_id):
        """获取用户"""
        return self.user_repository.find_by_id(user_id)

class BadUserRepository:
    """用户仓库类"""
    def find_by_id(self, user_id):
        """根据ID查找用户"""
        print(f"从数据库中查找用户: {user_id}")
        return {"id": user_id, "name": "张三", "email": "zhangsan@example.com"}

# 正确的示例：通过构造函数注入依赖
class UserRepository:
    """用户仓库类"""
    def find_by_id(self, user_id):
        """根据ID查找用户"""
        print(f"从数据库中查找用户: {user_id}")
        return {"id": user_id, "name": "张三", "email": "zhangsan@example.com"}

class UserService:
    """用户服务类"""
    def __init__(self, user_repository):
        # 优点：通过构造函数注入依赖，降低耦合度，便于测试和替换
        self.user_repository = user_repository
    
    def get_user(self, user_id):
        """获取用户"""
        return self.user_repository.find_by_id(user_id)

# 2. 控制反转
# 控制反转：将对象的创建和管理控制权从对象本身转移到外部容器或框架

# 简单的依赖注入容器
class Container:
    """依赖注入容器"""
    def __init__(self):
        self.services = {}
    
    def register(self, name, service):
        """注册服务
        
        Args:
            name: 服务名称
            service: 服务实例或工厂函数
        """
        self.services[name] = service
    
    def get(self, name):
        """获取服务
        
        Args:
            name: 服务名称
        
        Returns:
            服务实例
        """
        service = self.services.get(name)
        if callable(service):
            return service(self)
        return service

# 3. 构造注入
# 构造注入：通过构造函数注入依赖

class ProductRepository:
    """产品仓库类"""
    def find_by_id(self, product_id):
        """根据ID查找产品"""
        print(f"从数据库中查找产品: {product_id}")
        return {"id": product_id, "name": "产品1", "price": 100}

class OrderRepository:
    """订单仓库类"""
    def create(self, order):
        """创建订单"""
        print(f"创建订单: {order}")
        return {"id": 1, **order}

class OrderService:
    """订单服务类"""
    def __init__(self, order_repository, product_repository):
        # 构造注入：通过构造函数注入多个依赖
        self.order_repository = order_repository
        self.product_repository = product_repository
    
    def create_order(self, user_id, product_id, quantity):
        """创建订单"""
        product = self.product_repository.find_by_id(product_id)
        order = {
            "user_id": user_id,
            "product_id": product_id,
            "quantity": quantity,
            "total_price": product["price"] * quantity
        }
        return self.order_repository.create(order)

# 4. 配置注入
# 配置注入：通过配置文件或配置对象注入依赖

class Config:
    """配置类"""
    def __init__(self, database_url, api_key):
        self.database_url = database_url
        self.api_key = api_key

class Database:
    """数据库类"""
    def __init__(self, config):
        # 配置注入：通过配置对象注入依赖
        self.config = config
        print(f"连接到数据库: {config.database_url}")
    
    def query(self, sql):
        """执行查询"""
        print(f"执行SQL: {sql}")
        return []

# 5. 服务注册
# 服务注册：将服务注册到容器中，以便在需要时获取

def setup_container():
    """设置依赖注入容器"""
    container = Container()
    
    # 注册配置
    container.register("config", Config("mysql://localhost:3306/db", "api_key_123"))
    
    # 注册数据库
    container.register("database", lambda c: Database(c.get("config")))
    
    # 注册仓库
    container.register("user_repository", UserRepository())
    container.register("product_repository", ProductRepository())
    container.register("order_repository", OrderRepository())
    
    # 注册服务
    container.register("user_service", lambda c: UserService(c.get("user_repository")))
    container.register("order_service", lambda c: OrderService(
        c.get("order_repository"),
        c.get("product_repository")
    ))
    
    return container

# 6. 抽象依赖
# 抽象依赖：依赖抽象接口而不是具体实现

from abc import ABC, abstractmethod

class PaymentProcessor(ABC):
    """支付处理器抽象接口"""
    @abstractmethod
    def process_payment(self, amount):
        """处理支付
        
        Args:
            amount: 金额
        """
        pass

class CreditCardProcessor(PaymentProcessor):
    """信用卡支付处理器"""
    def process_payment(self, amount):
        """处理支付
        
        Args:
            amount: 金额
        """
        print(f"使用信用卡处理支付: {amount}")
        return True

class PayPalProcessor(PaymentProcessor):
    """PayPal支付处理器"""
    def process_payment(self, amount):
        """处理支付
        
        Args:
            amount: 金额
        """
        print(f"使用PayPal处理支付: {amount}")
        return True

class PaymentService:
    """支付服务类"""
    def __init__(self, payment_processor):
        # 抽象依赖：依赖抽象接口而不是具体实现
        self.payment_processor = payment_processor
    
    def pay(self, amount):
        """支付
        
        Args:
            amount: 金额
        """
        return self.payment_processor.process_payment(amount)

# 7. 依赖注入的优势
# 1. 降低耦合度：依赖关系由外部管理，而不是硬编码在类内部
# 2. 提高可测试性：可以轻松替换依赖为测试替身（如Mock）
# 3. 提高可维护性：依赖关系更加明确，便于理解和修改
# 4. 提高可扩展性：可以轻松替换实现，而不需要修改使用方代码

# 8. 依赖注入的实现方式
# 1. 构造注入：通过构造函数注入依赖
# 2. setter注入：通过setter方法注入依赖
# 3. 接口注入：通过实现特定接口注入依赖
# 4. 服务定位器：通过服务定位器获取依赖

# 运行示例
if __name__ == "__main__":
    print("=== 依赖管理示例 ===")
    
    # 1. 基本依赖注入示例
    print("\n1. 基本依赖注入示例:")
    user_repository = UserRepository()
    user_service = UserService(user_repository)
    user = user_service.get_user(1)
    print(f"获取用户: {user}")
    
    # 2. 控制反转示例
    print("\n2. 控制反转示例:")
    container = setup_container()
    
    # 从容器中获取服务
    user_service = container.get("user_service")
    user = user_service.get_user(2)
    print(f"获取用户: {user}")
    
    order_service = container.get("order_service")
    order = order_service.create_order(1, 1, 2)
    print(f"创建订单: {order}")
    
    # 3. 抽象依赖示例
    print("\n3. 抽象依赖示例:")
    # 使用信用卡支付
    credit_card_processor = CreditCardProcessor()
    payment_service = PaymentService(credit_card_processor)
    payment_service.pay(100)
    
    # 使用PayPal支付
    paypal_processor = PayPalProcessor()
    payment_service = PaymentService(paypal_processor)
    payment_service.pay(200)
    
    # 4. 依赖注入与测试
    print("\n4. 依赖注入与测试示例:")
    # 模拟用户仓库
    class MockUserRepository:
        """模拟用户仓库"""
        def find_by_id(self, user_id):
            """根据ID查找用户"""
            print(f"从模拟数据库中查找用户: {user_id}")
            return {"id": user_id, "name": "模拟用户", "email": "mock@example.com"}
    
    # 使用模拟仓库测试用户服务
    mock_user_repository = MockUserRepository()
    user_service = UserService(mock_user_repository)
    user = user_service.get_user(3)
    print(f"获取模拟用户: {user}")

# 常见误区说明
# 1. 过度使用依赖注入：为了使用依赖注入而使用依赖注入，导致代码不必要地复杂
# 2. 依赖注入容器滥用：将所有对象都交给容器管理，包括简单的无状态对象
# 3. 依赖过多：一个类依赖太多其他对象，违反单一职责原则
# 4. 循环依赖：两个或多个类相互依赖，导致初始化失败
# 5. 忽视抽象：依赖具体实现而不是抽象接口，降低了系统的灵活性

# 面试问法
# 1. 什么是依赖注入？它有什么优点？
# 2. 什么是控制反转？它与依赖注入有什么关系？
# 3. 依赖注入有哪些实现方式？
# 4. 如何使用依赖注入提高代码的可测试性？
# 5. 什么是依赖倒置原则？它与依赖注入有什么关系？
# 6. 如何避免依赖注入中的循环依赖？
# 7. 依赖注入容器的作用是什么？

# 总结
# 依赖管理是软件工程中的重要概念，它通过将对象的依赖关系从对象内部移到外部，由外部容器或框架来管理，从而降低系统的耦合度，提高代码的可测试性和可维护性。
# 依赖注入是实现依赖管理的重要方法，它包括构造注入、配置注入等多种方式。
# 控制反转是依赖注入的核心思想，它将对象的创建和管理控制权从对象本身转移到外部容器或框架。
# 服务注册是将服务注册到容器中，以便在需要时获取。
# 抽象依赖是依赖抽象接口而不是具体实现，它是实现依赖倒置原则的重要手段。
# 合理使用依赖注入可以提高系统的可测试性、可维护性和可扩展性，使系统更加灵活和健壮。

# 延伸学习建议
# 1. 学习依赖注入框架，如Spring、Dagger、Guice等
# 2. 学习控制反转容器的实现原理
# 3. 学习如何在大型项目中应用依赖注入
# 4. 学习如何使用依赖注入提高代码的可测试性
# 5. 学习依赖注入与其他设计模式的结合使用
# 6. 学习如何避免依赖注入中的常见问题
# 7. 阅读优秀的开源项目代码，学习其依赖管理的实践