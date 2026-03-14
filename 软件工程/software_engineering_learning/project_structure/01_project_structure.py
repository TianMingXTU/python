"""
文件名: 01_project_structure.py
主题: 代码结构与项目组织

学习目标:
1. 理解模块化设计的重要性
2. 理解分层架构的概念和优势
3. 理解包结构和目录结构设计的原则
4. 理解职责划分的方法
5. 理解依赖方向控制的重要性
6. 理解领域层/应用层/基础设施层的基本思想

核心概念详解:
- 模块化设计：将软件系统分解为独立的模块，每个模块负责特定的功能
- 分层架构：将软件系统分为不同的层次，每层有明确的职责和边界
- 包结构：组织代码的方式，将相关的模块放在同一个包中
- 目录结构设计：设计合理的目录结构，便于代码的组织和管理
- 职责划分：明确每个模块和组件的职责，避免职责重叠
- 依赖方向控制：控制模块之间的依赖关系，确保依赖方向是单向的
- 领域层/应用层/基础设施层：一种常见的分层架构，将系统分为不同的关注点

相关概念:
- 高内聚低耦合：模块内部的元素高度相关，模块之间的依赖关系最小化
- 依赖倒置原则：高层模块不依赖低层模块，两者都依赖抽象
- 六边形架构：一种架构风格，将核心业务逻辑与外部依赖分离
- 整洁架构：一种强调依赖方向控制的架构风格
- 微服务架构：将系统分解为独立的服务，每个服务有自己的职责和边界

工程意义:
- 良好的代码结构和项目组织可以提高代码的可维护性和可扩展性
- 模块化设计可以促进团队协作，减少代码冲突
- 分层架构可以使系统更容易理解和测试
- 依赖方向控制可以减少系统的耦合度，提高系统的稳定性
- 清晰的职责划分可以避免重复代码和职责重叠

架构关联:
- 代码结构和项目组织是系统架构的基础
- 合理的分层架构可以提高系统的可测试性和可维护性
- 依赖方向控制是架构设计的重要原则
- 领域层/应用层/基础设施层的划分是现代软件架构的常见实践

阅读建议:
- 看代码时重点关注模块之间的依赖关系
- 运行代码时观察不同层级之间的交互
- 思考如何将这些概念应用到实际项目中
"""

# 代码结构与项目组织示例

# 1. 模块化设计示例
# 模块化设计将软件系统分解为独立的模块，每个模块负责特定的功能

# 以下是一个简单的模块化设计示例
# 模块1：用户管理模块
class UserManager:
    """
    用户管理模块，负责用户的创建、查询和更新
    """
    def create_user(self, name, email):
        """创建用户"""
        print(f"创建用户: {name}, {email}")
        return {"id": 1, "name": name, "email": email}
    
    def get_user(self, user_id):
        """获取用户信息"""
        print(f"获取用户信息: {user_id}")
        return {"id": user_id, "name": "张三", "email": "zhangsan@example.com"}
    
    def update_user(self, user_id, name, email):
        """更新用户信息"""
        print(f"更新用户信息: {user_id}, {name}, {email}")
        return {"id": user_id, "name": name, "email": email}

# 模块2：订单管理模块
class OrderManager:
    """
    订单管理模块，负责订单的创建、查询和更新
    """
    def create_order(self, user_id, product_id, quantity):
        """创建订单"""
        print(f"创建订单: 用户{user_id}, 产品{product_id}, 数量{quantity}")
        return {"id": 1, "user_id": user_id, "product_id": product_id, "quantity": quantity}
    
    def get_order(self, order_id):
        """获取订单信息"""
        print(f"获取订单信息: {order_id}")
        return {"id": order_id, "user_id": 1, "product_id": 1, "quantity": 2}
    
    def update_order(self, order_id, quantity):
        """更新订单信息"""
        print(f"更新订单信息: {order_id}, 数量{quantity}")
        return {"id": order_id, "user_id": 1, "product_id": 1, "quantity": quantity}

# 2. 分层架构示例
# 分层架构将软件系统分为不同的层次，每层有明确的职责和边界

# 以下是一个简单的分层架构示例
# 表示层（Presentation Layer）
class APIController:
    """
    API控制器，负责处理HTTP请求和响应
    """
    def __init__(self, user_service, order_service):
        self.user_service = user_service
        self.order_service = order_service
    
    def create_user(self, name, email):
        """创建用户API"""
        return self.user_service.create_user(name, email)
    
    def create_order(self, user_id, product_id, quantity):
        """创建订单API"""
        return self.order_service.create_order(user_id, product_id, quantity)

# 业务逻辑层（Business Logic Layer）
class UserService:
    """
    用户服务，负责用户相关的业务逻辑
    """
    def __init__(self, user_repository):
        self.user_repository = user_repository
    
    def create_user(self, name, email):
        """创建用户"""
        # 业务逻辑处理
        if not name or not email:
            raise ValueError("用户名和邮箱不能为空")
        # 调用数据访问层
        return self.user_repository.save(name, email)

class OrderService:
    """
    订单服务，负责订单相关的业务逻辑
    """
    def __init__(self, order_repository, user_repository):
        self.order_repository = order_repository
        self.user_repository = user_repository
    
    def create_order(self, user_id, product_id, quantity):
        """创建订单"""
        # 业务逻辑处理
        if quantity <= 0:
            raise ValueError("订单数量必须大于0")
        # 检查用户是否存在
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")
        # 调用数据访问层
        return self.order_repository.save(user_id, product_id, quantity)

# 数据访问层（Data Access Layer）
class UserRepository:
    """
    用户仓库，负责用户数据的存储和检索
    """
    def save(self, name, email):
        """保存用户数据"""
        print(f"保存用户数据: {name}, {email}")
        return {"id": 1, "name": name, "email": email}
    
    def get_by_id(self, user_id):
        """根据ID获取用户数据"""
        print(f"获取用户数据: {user_id}")
        return {"id": user_id, "name": "张三", "email": "zhangsan@example.com"}

class OrderRepository:
    """
    订单仓库，负责订单数据的存储和检索
    """
    def save(self, user_id, product_id, quantity):
        """保存订单数据"""
        print(f"保存订单数据: 用户{user_id}, 产品{product_id}, 数量{quantity}")
        return {"id": 1, "user_id": user_id, "product_id": product_id, "quantity": quantity}

# 3. 目录结构设计示例
# 以下是一个推荐的目录结构设计
"""
project/
    ├── app/
    │   ├── api/              # API层，处理HTTP请求和响应
    │   ├── services/         # 业务逻辑层，实现核心业务逻辑
    │   ├── models/           # 数据模型层，定义数据结构
    │   └── schemas/          # 数据验证层，定义请求和响应结构
    ├── domain/               # 领域层，包含核心业务概念和规则
    │   ├── entities/         # 领域实体
    │   ├── value_objects/    # 值对象
    │   └── services/         # 领域服务
    ├── infrastructure/       # 基础设施层，提供外部依赖
    │   ├── database/         # 数据库相关
    │   ├── external/         # 外部服务集成
    │   └── logging/          # 日志相关
    ├── repositories/         # 数据访问层，负责数据存储和检索
    ├── tests/                # 测试目录
    │   ├── unit/             # 单元测试
    │   └── integration/      # 集成测试
    ├── config/               # 配置文件
    ├── scripts/              # 脚本文件
    └── main.py               # 应用入口
"""

# 4. 依赖方向控制示例
# 依赖方向控制确保模块之间的依赖关系是单向的，避免循环依赖

# 以下是一个依赖方向控制的示例
# 正确的依赖方向：高层模块依赖低层模块，低层模块不依赖高层模块

# 错误的依赖方向示例
class BadExample:
    """
    错误的依赖方向示例
    问题：高层模块和低层模块相互依赖，形成循环依赖
    """
    class HighLevelModule:
        """高层模块"""
        def __init__(self, low_level_module):
            self.low_level_module = low_level_module
        
        def do_something(self):
            # 高层模块调用低层模块
            return self.low_level_module.do_something()
    
    class LowLevelModule:
        """低层模块"""
        def __init__(self, high_level_module):
            self.high_level_module = high_level_module
        
        def do_something(self):
            # 低层模块调用高层模块，形成循环依赖
            return self.high_level_module.do_something_else()
    
    def run(self):
        # 无法实例化，因为存在循环依赖
        try:
            low_level = self.LowLevelModule(None)
            high_level = self.HighLevelModule(low_level)
            low_level.high_level_module = high_level
            high_level.do_something()
        except Exception as e:
            print(f"错误：{e}")

# 正确的依赖方向示例
class GoodExample:
    """
    正确的依赖方向示例
    正确：高层模块依赖低层模块，低层模块不依赖高层模块
    """
    class LowLevelModule:
        """低层模块"""
        def do_something(self):
            return "低层模块执行任务"
    
    class HighLevelModule:
        """
        高层模块
        依赖低层模块，但低层模块不依赖高层模块
        """
        def __init__(self, low_level_module):
            self.low_level_module = low_level_module
        
        def do_something(self):
            # 高层模块调用低层模块
            result = self.low_level_module.do_something()
            return f"高层模块处理结果: {result}"
    
    def run(self):
        # 正确的实例化顺序
        low_level = self.LowLevelModule()
        high_level = self.HighLevelModule(low_level)
        result = high_level.do_something()
        print(result)

# 5. 领域层/应用层/基础设施层示例
# 领域层/应用层/基础设施层是一种常见的分层架构

# 领域层：包含核心业务概念和规则
class DomainLayer:
    """
    领域层，包含核心业务概念和规则
    """
    class User:
        """用户领域实体"""
        def __init__(self, id, name, email):
            self.id = id
            self.name = name
            self.email = email
        
        def validate(self):
            """验证用户数据"""
            if not self.name:
                raise ValueError("用户名不能为空")
            if not self.email:
                raise ValueError("邮箱不能为空")
            return True
    
    class Order:
        """订单领域实体"""
        def __init__(self, id, user_id, product_id, quantity):
            self.id = id
            self.user_id = user_id
            self.product_id = product_id
            self.quantity = quantity
        
        def validate(self):
            """验证订单数据"""
            if self.quantity <= 0:
                raise ValueError("订单数量必须大于0")
            return True

# 应用层：协调领域对象完成业务功能
class ApplicationLayer:
    """
    应用层，协调领域对象完成业务功能
    """
    def __init__(self, user_repository, order_repository):
        self.user_repository = user_repository
        self.order_repository = order_repository
    
    def create_user(self, name, email):
        """创建用户"""
        # 创建领域实体
        user = DomainLayer.User(None, name, email)
        # 验证数据
        user.validate()
        # 保存数据
        return self.user_repository.save(user)
    
    def create_order(self, user_id, product_id, quantity):
        """创建订单"""
        # 检查用户是否存在
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")
        # 创建领域实体
        order = DomainLayer.Order(None, user_id, product_id, quantity)
        # 验证数据
        order.validate()
        # 保存数据
        return self.order_repository.save(order)

# 基础设施层：提供外部依赖
class InfrastructureLayer:
    """
    基础设施层，提供外部依赖
    """
    class UserRepository:
        """用户仓库"""
        def save(self, user):
            """保存用户"""
            print(f"保存用户: {user.name}, {user.email}")
            user.id = 1
            return user
        
        def get_by_id(self, user_id):
            """根据ID获取用户"""
            print(f"获取用户: {user_id}")
            return DomainLayer.User(user_id, "张三", "zhangsan@example.com")
    
    class OrderRepository:
        """订单仓库"""
        def save(self, order):
            """保存订单"""
            print(f"保存订单: 用户{order.user_id}, 产品{order.product_id}, 数量{order.quantity}")
            order.id = 1
            return order

# 运行示例
if __name__ == "__main__":
    print("=== 代码结构与项目组织示例 ===")
    
    # 1. 模块化设计示例
    print("\n1. 模块化设计示例:")
    user_manager = UserManager()
    order_manager = OrderManager()
    user_manager.create_user("张三", "zhangsan@example.com")
    order_manager.create_order(1, 1, 2)
    
    # 2. 分层架构示例
    print("\n2. 分层架构示例:")
    user_repository = UserRepository()
    order_repository = OrderRepository()
    user_service = UserService(user_repository)
    order_service = OrderService(order_repository, user_repository)
    api_controller = APIController(user_service, order_service)
    api_controller.create_user("李四", "lisi@example.com")
    api_controller.create_order(1, 1, 3)
    
    # 3. 依赖方向控制示例
    print("\n3. 依赖方向控制示例:")
    print("错误的依赖方向:")
    bad_example = BadExample()
    bad_example.run()
    print("\n正确的依赖方向:")
    good_example = GoodExample()
    good_example.run()
    
    # 4. 领域层/应用层/基础设施层示例
    print("\n4. 领域层/应用层/基础设施层示例:")
    user_repo = InfrastructureLayer.UserRepository()
    order_repo = InfrastructureLayer.OrderRepository()
    app_service = ApplicationLayer(user_repo, order_repo)
    app_service.create_user("王五", "wangwu@example.com")
    app_service.create_order(1, 1, 4)

# 常见误区说明
# 1. 目录结构过于简单：不考虑模块化和分层，所有代码都放在一个目录中
# 2. 依赖方向混乱：高层模块和低层模块相互依赖，形成循环依赖
# 3. 职责划分不清晰：一个模块负责多个不相关的功能
# 4. 过度设计：为了追求完美的架构而过度复杂，增加了维护成本
# 5. 忽视测试：目录结构设计时没有考虑测试的方便性

# 面试问法
# 1. 你如何设计一个项目的目录结构？
# 2. 什么是分层架构？它有什么优势？
# 3. 如何控制模块之间的依赖方向？
# 4. 什么是领域层、应用层和基础设施层？它们各自的职责是什么？
# 5. 如何避免循环依赖？
# 6. 模块化设计的优势是什么？
# 7. 你在项目中使用过哪些架构模式？

# 总结
# 代码结构与项目组织是软件工程的重要组成部分，它直接影响系统的可维护性、可扩展性和可测试性。
# 模块化设计将系统分解为独立的模块，每个模块负责特定的功能，便于团队协作和代码管理。
# 分层架构将系统分为不同的层次，每层有明确的职责和边界，使系统更容易理解和测试。
# 依赖方向控制确保模块之间的依赖关系是单向的，避免循环依赖，提高系统的稳定性。
# 领域层/应用层/基础设施层是一种常见的分层架构，它将系统分为不同的关注点，便于系统的演进和维护。

# 延伸学习建议
# 1. 学习领域驱动设计（DDD），深入理解领域层的设计
# 2. 学习微服务架构，了解如何将系统分解为独立的服务
# 3. 学习容器化技术，如Docker，了解如何打包和部署应用
# 4. 学习持续集成和持续交付，了解如何自动化构建和部署流程
# 5. 学习代码审查工具，如SonarQube，了解如何提高代码质量
# 6. 学习架构设计模式，如六边形架构、整洁架构等
# 7. 参与大型项目，实践代码结构和项目组织的最佳实践