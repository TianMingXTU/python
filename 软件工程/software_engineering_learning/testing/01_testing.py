"""
文件名: 01_testing.py
主题: 测试工程

学习目标:
1. 理解单元测试的概念和重要性
2. 理解集成测试的概念和适用场景
3. 理解Mock、Fake、Stub、Spy的基本概念
4. 理解测试覆盖率的重要性
5. 理解可测试性设计的原则
6. 掌握使用pytest进行测试的方法

核心概念详解:
- 单元测试：测试软件系统中的最小可测试单元，通常是函数或方法
- 集成测试：测试多个组件或模块之间的交互
- Mock：模拟对象，用于替换真实对象，控制其行为
- Fake：简化的真实实现，用于测试
- Stub：提供固定响应的对象，用于测试
- Spy：记录调用信息的对象，用于测试
- 测试覆盖率：衡量测试代码覆盖被测试代码的程度
- 可测试性设计：设计代码时考虑测试的方便性

相关概念:
- 测试框架：用于编写和运行测试的工具，如pytest、unittest等
- 测试替身：用于替换真实依赖的对象，如Mock、Fake、Stub、Spy等
- 断言：用于验证测试结果是否符合预期
- 测试套件：一组相关的测试用例
- 测试用例：单个测试场景

工程意义:
- 测试可以确保代码的正确性和可靠性
- 测试可以防止回归，保护代码在修改后仍然正常工作
- 测试可以提高代码的可维护性和可扩展性
- 测试可以促进良好的设计，因为可测试的代码通常是设计良好的代码
- 测试可以作为代码的文档，说明代码的预期行为

架构关联:
- 测试是软件架构的重要组成部分
- 良好的架构设计应该考虑可测试性
- 依赖注入、控制反转等设计模式可以提高代码的可测试性
- 模块化设计可以使测试更加容易

阅读建议:
- 看代码时重点关注测试的编写方法和测试替身的使用
- 思考如何提高代码的可测试性
- 理解测试在软件工程中的重要作用
"""

# 测试工程示例

# 1. 单元测试
# 单元测试：测试软件系统中的最小可测试单元，通常是函数或方法

# 被测试的代码
class Calculator:
    """计算器类"""
    def add(self, a, b):
        """加法
        
        Args:
            a: 第一个数
            b: 第二个数
        
        Returns:
            两数之和
        """
        return a + b
    
    def subtract(self, a, b):
        """减法
        
        Args:
            a: 被减数
            b: 减数
        
        Returns:
            两数之差
        """
        return a - b
    
    def multiply(self, a, b):
        """乘法
        
        Args:
            a: 第一个数
            b: 第二个数
        
        Returns:
            两数之积
        """
        return a * b
    
    def divide(self, a, b):
        """除法
        
        Args:
            a: 被除数
            b: 除数
        
        Returns:
            两数之商
        
        Raises:
            ZeroDivisionError: 当除数为0时
        """
        if b == 0:
            raise ZeroDivisionError("除数不能为0")
        return a / b

# 单元测试
import pytest

class TestCalculator:
    """计算器测试类"""
    def setup_method(self):
        """设置测试环境"""
        self.calculator = Calculator()
    
    def test_add(self):
        """测试加法"""
        assert self.calculator.add(1, 2) == 3
        assert self.calculator.add(-1, 1) == 0
        assert self.calculator.add(0, 0) == 0
    
    def test_subtract(self):
        """测试减法"""
        assert self.calculator.subtract(5, 3) == 2
        assert self.calculator.subtract(3, 5) == -2
        assert self.calculator.subtract(0, 0) == 0
    
    def test_multiply(self):
        """测试乘法"""
        assert self.calculator.multiply(2, 3) == 6
        assert self.calculator.multiply(-1, 1) == -1
        assert self.calculator.multiply(0, 5) == 0
    
    def test_divide(self):
        """测试除法"""
        assert self.calculator.divide(6, 3) == 2
        assert self.calculator.divide(5, 2) == 2.5
        assert self.calculator.divide(0, 1) == 0
    
    def test_divide_by_zero(self):
        """测试除以零"""
        with pytest.raises(ZeroDivisionError):
            self.calculator.divide(1, 0)

# 2. 集成测试
# 集成测试：测试多个组件或模块之间的交互

# 被测试的代码
class UserRepository:
    """用户仓库类"""
    def __init__(self):
        self.users = {}
        self.next_id = 1
    
    def save(self, user):
        """保存用户
        
        Args:
            user: 用户对象
        
        Returns:
            保存后的用户对象（包含ID）
        """
        if "id" not in user:
            user["id"] = self.next_id
            self.next_id += 1
        self.users[user["id"]] = user
        return user
    
    def find_by_id(self, user_id):
        """根据ID查找用户
        
        Args:
            user_id: 用户ID
        
        Returns:
            用户对象，如果不存在则返回None
        """
        return self.users.get(user_id)

class UserService:
    """用户服务类"""
    def __init__(self, user_repository):
        self.user_repository = user_repository
    
    def create_user(self, name, email):
        """创建用户
        
        Args:
            name: 用户名
            email: 邮箱
        
        Returns:
            创建的用户对象
        """
        user = {"name": name, "email": email}
        return self.user_repository.save(user)
    
    def get_user(self, user_id):
        """获取用户
        
        Args:
            user_id: 用户ID
        
        Returns:
            用户对象，如果不存在则返回None
        """
        return self.user_repository.find_by_id(user_id)

# 集成测试
class TestUserService:
    """用户服务测试类"""
    def setup_method(self):
        """设置测试环境"""
        self.user_repository = UserRepository()
        self.user_service = UserService(self.user_repository)
    
    def test_create_user(self):
        """测试创建用户"""
        user = self.user_service.create_user("张三", "zhangsan@example.com")
        assert user["id"] is not None
        assert user["name"] == "张三"
        assert user["email"] == "zhangsan@example.com"
    
    def test_get_user(self):
        """测试获取用户"""
        # 创建用户
        user = self.user_service.create_user("李四", "lisi@example.com")
        user_id = user["id"]
        
        # 获取用户
        retrieved_user = self.user_service.get_user(user_id)
        assert retrieved_user is not None
        assert retrieved_user["id"] == user_id
        assert retrieved_user["name"] == "李四"
        assert retrieved_user["email"] == "lisi@example.com"
    
    def test_get_nonexistent_user(self):
        """测试获取不存在的用户"""
        assert self.user_service.get_user(999) is None

# 3. Mock、Fake、Stub、Spy
# 测试替身：用于替换真实依赖的对象

# 3.1 Mock
# Mock：模拟对象，用于替换真实对象，控制其行为

from unittest.mock import Mock

class TestWithMock:
    """使用Mock的测试类"""
    def test_mock(self):
        """测试Mock的使用"""
        # 创建Mock对象
        mock_repository = Mock()
        
        # 设置Mock的行为
        mock_repository.find_by_id.return_value = {"id": 1, "name": "张三", "email": "zhangsan@example.com"}
        
        # 使用Mock对象
        user_service = UserService(mock_repository)
        user = user_service.get_user(1)
        
        # 验证结果
        assert user["id"] == 1
        assert user["name"] == "张三"
        
        # 验证Mock被调用
        mock_repository.find_by_id.assert_called_once_with(1)

# 3.2 Fake
# Fake：简化的真实实现，用于测试

class FakeUserRepository:
    """模拟用户仓库"""
    def __init__(self):
        self.users = {1: {"id": 1, "name": "张三", "email": "zhangsan@example.com"}}
    
    def save(self, user):
        """保存用户"""
        if "id" not in user:
            user["id"] = len(self.users) + 1
        self.users[user["id"]] = user
        return user
    
    def find_by_id(self, user_id):
        """根据ID查找用户"""
        return self.users.get(user_id)

class TestWithFake:
    """使用Fake的测试类"""
    def test_fake(self):
        """测试Fake的使用"""
        # 使用Fake对象
        fake_repository = FakeUserRepository()
        user_service = UserService(fake_repository)
        
        # 测试获取用户
        user = user_service.get_user(1)
        assert user["id"] == 1
        assert user["name"] == "张三"
        
        # 测试创建用户
        new_user = user_service.create_user("李四", "lisi@example.com")
        assert new_user["id"] == 2
        assert new_user["name"] == "李四"

# 3.3 Stub
# Stub：提供固定响应的对象，用于测试

class StubUserRepository:
    """用户仓库Stub"""
    def save(self, user):
        """保存用户"""
        return {"id": 1, "name": user["name"], "email": user["email"]}
    
    def find_by_id(self, user_id):
        """根据ID查找用户"""
        return {"id": user_id, "name": "张三", "email": "zhangsan@example.com"}

class TestWithStub:
    """使用Stub的测试类"""
    def test_stub(self):
        """测试Stub的使用"""
        # 使用Stub对象
        stub_repository = StubUserRepository()
        user_service = UserService(stub_repository)
        
        # 测试获取用户
        user = user_service.get_user(1)
        assert user["id"] == 1
        assert user["name"] == "张三"
        
        # 测试创建用户
        new_user = user_service.create_user("李四", "lisi@example.com")
        assert new_user["id"] == 1
        assert new_user["name"] == "李四"

# 3.4 Spy
# Spy：记录调用信息的对象，用于测试

class SpyUserRepository:
    """用户仓库Spy"""
    def __init__(self):
        self.save_calls = []
        self.find_by_id_calls = []
    
    def save(self, user):
        """保存用户"""
        self.save_calls.append(user)
        return {"id": 1, "name": user["name"], "email": user["email"]}
    
    def find_by_id(self, user_id):
        """根据ID查找用户"""
        self.find_by_id_calls.append(user_id)
        return {"id": user_id, "name": "张三", "email": "zhangsan@example.com"}

class TestWithSpy:
    """使用Spy的测试类"""
    def test_spy(self):
        """测试Spy的使用"""
        # 使用Spy对象
        spy_repository = SpyUserRepository()
        user_service = UserService(spy_repository)
        
        # 测试获取用户
        user = user_service.get_user(1)
        assert user["id"] == 1
        assert len(spy_repository.find_by_id_calls) == 1
        assert spy_repository.find_by_id_calls[0] == 1
        
        # 测试创建用户
        new_user = user_service.create_user("李四", "lisi@example.com")
        assert new_user["id"] == 1
        assert len(spy_repository.save_calls) == 1
        assert spy_repository.save_calls[0]["name"] == "李四"
        assert spy_repository.save_calls[0]["email"] == "lisi@example.com"

# 4. 测试覆盖率
# 测试覆盖率：衡量测试代码覆盖被测试代码的程度

# 为了提高测试覆盖率，我们需要测试更多的场景

class TestCalculatorCoverage:
    """计算器测试类（提高覆盖率）"""
    def setup_method(self):
        """设置测试环境"""
        self.calculator = Calculator()
    
    def test_add(self):
        """测试加法"""
        assert self.calculator.add(1, 2) == 3
        assert self.calculator.add(-1, 1) == 0
        assert self.calculator.add(0, 0) == 0
        assert self.calculator.add(100, 200) == 300
        assert self.calculator.add(-100, -200) == -300
    
    def test_subtract(self):
        """测试减法"""
        assert self.calculator.subtract(5, 3) == 2
        assert self.calculator.subtract(3, 5) == -2
        assert self.calculator.subtract(0, 0) == 0
        assert self.calculator.subtract(100, 50) == 50
        assert self.calculator.subtract(50, 100) == -50
    
    def test_multiply(self):
        """测试乘法"""
        assert self.calculator.multiply(2, 3) == 6
        assert self.calculator.multiply(-1, 1) == -1
        assert self.calculator.multiply(0, 5) == 0
        assert self.calculator.multiply(10, 10) == 100
        assert self.calculator.multiply(-2, -3) == 6
    
    def test_divide(self):
        """测试除法"""
        assert self.calculator.divide(6, 3) == 2
        assert self.calculator.divide(5, 2) == 2.5
        assert self.calculator.divide(0, 1) == 0
        assert self.calculator.divide(10, 2) == 5
        assert self.calculator.divide(7, 3) == 7/3
    
    def test_divide_by_zero(self):
        """测试除以零"""
        with pytest.raises(ZeroDivisionError):
            self.calculator.divide(1, 0)
        with pytest.raises(ZeroDivisionError):
            self.calculator.divide(0, 0)
        with pytest.raises(ZeroDivisionError):
            self.calculator.divide(-1, 0)

# 5. 可测试性设计
# 可测试性设计：设计代码时考虑测试的方便性

# 不好的设计：难以测试
class BadDesign:
    """不好的设计"""
    def __init__(self):
        # 问题：直接在构造函数中创建依赖，难以替换为测试替身
        self.database = self._create_database()
    
    def _create_database(self):
        """创建数据库连接"""
        # 实际代码中可能会连接真实数据库
        return {"connected": True}
    
    def get_data(self, id):
        """获取数据"""
        # 问题：直接使用内部创建的依赖，难以测试
        if self.database["connected"]:
            return {"id": id, "data": "test"}
        return None

# 好的设计：易于测试
class GoodDesign:
    """好的设计"""
    def __init__(self, database=None):
        # 优点：通过构造函数注入依赖，便于测试时替换为测试替身
        self.database = database or self._create_database()
    
    def _create_database(self):
        """创建数据库连接"""
        return {"connected": True}
    
    def get_data(self, id):
        """获取数据"""
        if self.database["connected"]:
            return {"id": id, "data": "test"}
        return None

# 测试好的设计
class TestGoodDesign:
    """测试好的设计"""
    def test_get_data(self):
        """测试获取数据"""
        # 使用真实依赖
        good_design = GoodDesign()
        data = good_design.get_data(1)
        assert data["id"] == 1
        assert data["data"] == "test"
    
    def test_get_data_with_mock(self):
        """使用Mock测试获取数据"""
        # 使用Mock依赖
        mock_database = {"connected": True}
        good_design = GoodDesign(mock_database)
        data = good_design.get_data(1)
        assert data["id"] == 1
        assert data["data"] == "test"
    
    def test_get_data_with_disconnected_database(self):
        """测试数据库断开连接的情况"""
        # 使用模拟的断开连接的数据库
        disconnected_database = {"connected": False}
        good_design = GoodDesign(disconnected_database)
        data = good_design.get_data(1)
        assert data is None

# 运行测试
if __name__ == "__main__":
    print("=== 测试工程示例 ===")
    
    # 运行单元测试
    print("\n1. 运行单元测试:")
    pytest.main([__file__, "-v", "-k", "TestCalculator"])
    
    # 运行集成测试
    print("\n2. 运行集成测试:")
    pytest.main([__file__, "-v", "-k", "TestUserService"])
    
    # 运行Mock测试
    print("\n3. 运行Mock测试:")
    pytest.main([__file__, "-v", "-k", "TestWithMock"])
    
    # 运行Fake测试
    print("\n4. 运行Fake测试:")
    pytest.main([__file__, "-v", "-k", "TestWithFake"])
    
    # 运行Stub测试
    print("\n5. 运行Stub测试:")
    pytest.main([__file__, "-v", "-k", "TestWithStub"])
    
    # 运行Spy测试
    print("\n6. 运行Spy测试:")
    pytest.main([__file__, "-v", "-k", "TestWithSpy"])
    
    # 运行测试覆盖率测试
    print("\n7. 运行测试覆盖率测试:")
    pytest.main([__file__, "-v", "-k", "TestCalculatorCoverage"])
    
    # 运行可测试性设计测试
    print("\n8. 运行可测试性设计测试:")
    pytest.main([__file__, "-v", "-k", "TestGoodDesign"])

# 常见误区说明
# 1. 测试过于复杂：测试代码比被测试代码更复杂，难以维护
# 2. 测试依赖外部资源：测试依赖数据库、网络等外部资源，导致测试不稳定
# 3. 测试覆盖率过低：测试没有覆盖足够的代码路径，无法发现潜在问题
# 4. 测试速度过慢：测试运行时间过长，影响开发效率
# 5. 测试耦合度高：测试与实现细节耦合，导致实现修改时需要修改大量测试
# 6. 忽视边界情况：测试没有覆盖边界情况，如空输入、极端值等
# 7. 测试断言不明确：测试断言不够明确，无法清楚地表达预期行为

# 面试问法
# 1. 什么是单元测试？它与集成测试有什么区别？
# 2. 什么是Mock、Fake、Stub、Spy？它们有什么区别？
# 3. 如何提高代码的可测试性？
# 4. 测试覆盖率的重要性是什么？如何提高测试覆盖率？
# 5. 如何编写好的测试用例？
# 6. 测试在软件工程中的作用是什么？
# 7. 如何处理测试中的外部依赖？

# 总结
# 测试工程是软件工程的重要组成部分，它可以确保代码的正确性和可靠性，防止回归，提高代码的可维护性和可扩展性。
# 单元测试测试软件系统中的最小可测试单元，通常是函数或方法。
# 集成测试测试多个组件或模块之间的交互。
# Mock、Fake、Stub、Spy是常用的测试替身，用于替换真实依赖，使测试更加稳定和可控。
# 测试覆盖率衡量测试代码覆盖被测试代码的程度，提高测试覆盖率可以发现更多潜在问题。
# 可测试性设计是设计代码时考虑测试的方便性，良好的可测试性设计可以使测试更加容易和有效。
# 合理使用测试工具和技术可以提高测试的效率和效果，为软件质量保驾护航。

# 延伸学习建议
# 1. 学习更多测试框架，如unittest、pytest、nose等
# 2. 学习测试驱动开发（TDD），了解如何先写测试再实现代码
# 3. 学习行为驱动开发（BDD），了解如何通过自然语言描述测试场景
# 4. 学习测试覆盖率工具，如coverage.py，了解如何测量和提高测试覆盖率
# 5. 学习如何测试复杂系统，如分布式系统、并发系统等
# 6. 学习如何设计可测试的代码，了解依赖注入、控制反转等设计模式
# 7. 参与大型项目，实践测试工程的最佳实践