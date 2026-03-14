"""
文件名: 01_solid_principles.py
主题: SOLID原则

学习目标:
1. 理解单一职责原则（SRP）
2. 理解开闭原则（OCP）
3. 理解里氏替换原则（LSP）
4. 理解接口隔离原则（ISP）
5. 理解依赖倒置原则（DIP）
6. 理解SOLID原则之间的关系

核心概念详解:
- 单一职责原则：一个类应该只有一个引起它变化的原因
- 开闭原则：软件实体（类、模块、函数等）应该对扩展开放，对修改关闭
- 里氏替换原则：子类应该能够替换父类而不影响程序的正确性
- 接口隔离原则：客户端不应该依赖它不使用的接口
- 依赖倒置原则：高层模块不应该依赖低层模块，两者都应该依赖抽象

相关概念:
- 耦合：模块之间的依赖程度
- 内聚：模块内部元素的相关程度
- 抽象：将具体事物的共同特征提取出来，形成抽象概念
- 接口：类对外暴露的方法和属性
- 多态：不同对象对同一消息做出不同的响应

工程意义:
- SOLID原则是面向对象设计的基本原则，遵循这些原则可以提高代码的可维护性和可扩展性
- 单一职责原则可以减少类的复杂度，提高代码的可维护性
- 开闭原则可以使系统更容易扩展，而不需要修改现有代码
- 里氏替换原则可以保证继承关系的正确性，避免运行时错误
- 接口隔离原则可以减少客户端对不需要的接口的依赖，提高系统的灵活性
- 依赖倒置原则可以减少系统的耦合度，提高系统的可测试性和可维护性

架构关联:
- SOLID原则是软件架构设计的基础
- 良好的SOLID原则应用可以提高系统的可维护性和可扩展性
- 依赖倒置原则是依赖注入和控制反转的基础
- 接口隔离原则有助于设计清晰的接口层次结构

阅读建议:
- 看代码时重点关注每个原则的错误示例和改进示例
- 思考如何将这些原则应用到实际项目中
- 理解SOLID原则之间的关系
"""

# SOLID原则示例

# 1. 单一职责原则（SRP）
# 单一职责原则：一个类应该只有一个引起它变化的原因

# 错误的示例
class BadUserService:
    """用户服务类（违反单一职责原则）"""
    def __init__(self):
        pass
    
    def create_user(self, name, email):
        """创建用户"""
        print(f"创建用户: {name}, {email}")
        return {"id": 1, "name": name, "email": email}
    
    def send_email(self, user, message):
        """发送邮件"""
        # 问题：用户服务类不应该负责发送邮件，这违反了单一职责原则
        print(f"发送邮件到 {user['email']}: {message}")
    
    def save_to_database(self, user):
        """保存用户到数据库"""
        # 问题：用户服务类不应该负责数据库操作，这违反了单一职责原则
        print(f"保存用户到数据库: {user['name']}")

# 正确的示例
class UserService:
    """用户服务类"""
    def __init__(self, email_service, user_repository):
        self.email_service = email_service
        self.user_repository = user_repository
    
    def create_user(self, name, email):
        """创建用户"""
        user = {"id": 1, "name": name, "email": email}
        self.user_repository.save(user)
        return user

class EmailService:
    """邮件服务类"""
    def send_email(self, email, message):
        """发送邮件"""
        print(f"发送邮件到 {email}: {message}")

class UserRepository:
    """用户仓库类"""
    def save(self, user):
        """保存用户到数据库"""
        print(f"保存用户到数据库: {user['name']}")

# 2. 开闭原则（OCP）
# 开闭原则：软件实体（类、模块、函数等）应该对扩展开放，对修改关闭

# 错误的示例
class BadShapeCalculator:
    """形状计算器（违反开闭原则）"""
    def calculate_area(self, shape_type, *args):
        """计算面积"""
        # 问题：每次添加新的形状类型，都需要修改这个方法，违反了开闭原则
        if shape_type == "rectangle":
            width, height = args
            return width * height
        elif shape_type == "circle":
            radius, = args
            import math
            return math.pi * radius ** 2
        else:
            raise ValueError(f"不支持的形状类型: {shape_type}")

# 正确的示例
from abc import ABC, abstractmethod

class Shape(ABC):
    """形状抽象类"""
    @abstractmethod
    def area(self):
        """计算面积"""
        pass

class Rectangle(Shape):
    """矩形类"""
    def __init__(self, width, height):
        self.width = width
        self.height = height
    
    def area(self):
        """计算面积"""
        return self.width * self.height

class Circle(Shape):
    """圆形类"""
    def __init__(self, radius):
        self.radius = radius
    
    def area(self):
        """计算面积"""
        import math
        return math.pi * self.radius ** 2

class GoodShapeCalculator:
    """形状计算器"""
    def calculate_area(self, shape):
        """计算面积"""
        # 优点：支持扩展新的形状类型，不需要修改现有代码
        return shape.area()

# 3. 里氏替换原则（LSP）
# 里氏替换原则：子类应该能够替换父类而不影响程序的正确性

# 错误的示例
class Bird:
    """鸟类"""
    def fly(self):
        """飞行"""
        print("鸟在飞行")

class Penguin(Bird):
    """企鹅类"""
    def fly(self):
        """飞行"""
        # 问题：企鹅不会飞，重写fly方法会导致里氏替换原则被违反
        raise Exception("企鹅不会飞")

# 正确的示例
class Animal(ABC):
    """动物抽象类"""
    @abstractmethod
    def move(self):
        """移动"""
        pass

class Bird(Animal):
    """鸟类"""
    def move(self):
        """移动"""
        print("鸟在飞行")

class Penguin(Animal):
    """企鹅类"""
    def move(self):
        """移动"""
        print("企鹅在行走")

# 4. 接口隔离原则（ISP）
# 接口隔离原则：客户端不应该依赖它不使用的接口

# 错误的示例
class BadWorker(ABC):
    """工人接口（违反接口隔离原则）"""
    @abstractmethod
    def work(self):
        """工作"""
        pass
    
    @abstractmethod
    def eat(self):
        """吃饭"""
        pass

class RobotWorker(BadWorker):
    """机器人工人"""
    def work(self):
        """工作"""
        print("机器人在工作")
    
    def eat(self):
        """吃饭"""
        # 问题：机器人不需要吃饭，但是必须实现eat方法，违反了接口隔离原则
        pass

# 正确的示例
class Workable(ABC):
    """可工作接口"""
    @abstractmethod
    def work(self):
        """工作"""
        pass

class Eatable(ABC):
    """可吃饭接口"""
    @abstractmethod
    def eat(self):
        """吃饭"""
        pass

class HumanWorker(Workable, Eatable):
    """人类工人"""
    def work(self):
        """工作"""
        print("人类在工作")
    
    def eat(self):
        """吃饭"""
        print("人类在吃饭")

class GoodRobotWorker(Workable):
    """机器人工人"""
    def work(self):
        """工作"""
        print("机器人在工作")

# 5. 依赖倒置原则（DIP）
# 依赖倒置原则：高层模块不应该依赖低层模块，两者都应该依赖抽象

# 错误的示例
class BadLightBulb:
    """灯泡类"""
    def turn_on(self):
        """打开"""
        print("灯泡打开了")
    
    def turn_off(self):
        """关闭"""
        print("灯泡关闭了")

class BadSwitch:
    """开关类（违反依赖倒置原则）"""
    def __init__(self, bulb):
        # 问题：开关类直接依赖灯泡类，违反了依赖倒置原则
        self.bulb = bulb
    
    def operate(self, status):
        """操作"""
        if status:
            self.bulb.turn_on()
        else:
            self.bulb.turn_off()

# 正确的示例
class Switchable(ABC):
    """可开关接口"""
    @abstractmethod
    def turn_on(self):
        """打开"""
        pass
    
    @abstractmethod
    def turn_off(self):
        """关闭"""
        pass

class GoodLightBulb(Switchable):
    """灯泡类"""
    def turn_on(self):
        """打开"""
        print("灯泡打开了")
    
    def turn_off(self):
        """关闭"""
        print("灯泡关闭了")

class Fan(Switchable):
    """风扇类"""
    def turn_on(self):
        """打开"""
        print("风扇打开了")
    
    def turn_off(self):
        """关闭"""
        print("风扇关闭了")

class GoodSwitch:
    """开关类"""
    def __init__(self, device):
        # 优点：开关类依赖抽象接口，而不是具体实现
        self.device = device
    
    def operate(self, status):
        """操作"""
        if status:
            self.device.turn_on()
        else:
            self.device.turn_off()

# 6. SOLID原则的综合应用
# 以下是一个综合应用SOLID原则的示例

class PaymentProcessor(ABC):
    """支付处理器抽象类"""
    @abstractmethod
    def process_payment(self, amount):
        """处理支付"""
        pass

class CreditCardProcessor(PaymentProcessor):
    """信用卡支付处理器"""
    def process_payment(self, amount):
        """处理支付"""
        print(f"使用信用卡处理支付: {amount}")
        return True

class PayPalProcessor(PaymentProcessor):
    """PayPal支付处理器"""
    def process_payment(self, amount):
        """处理支付"""
        print(f"使用PayPal处理支付: {amount}")
        return True

class Order:
    """订单类"""
    def __init__(self, order_id, items):
        self.order_id = order_id
        self.items = items
    
    def calculate_total(self):
        """计算订单总额"""
        total = 0
        for item in self.items:
            total += item['price'] * item['quantity']
        return total

class OrderService:
    """订单服务类"""
    def __init__(self, payment_processor):
        # 依赖倒置原则：依赖抽象接口
        self.payment_processor = payment_processor
    
    def process_order(self, order):
        """处理订单"""
        total = order.calculate_total()
        print(f"订单总额: {total}")
        # 里氏替换原则：可以使用任何实现了PaymentProcessor接口的处理器
        return self.payment_processor.process_payment(total)

# 运行示例
if __name__ == "__main__":
    print("=== SOLID原则示例 ===")
    
    # 1. 单一职责原则示例
    print("\n1. 单一职责原则示例:")
    email_service = EmailService()
    user_repository = UserRepository()
    user_service = UserService(email_service, user_repository)
    user = user_service.create_user("张三", "zhangsan@example.com")
    email_service.send_email(user['email'], "欢迎注册")
    
    # 2. 开闭原则示例
    print("\n2. 开闭原则示例:")
    calculator = GoodShapeCalculator()
    rectangle = Rectangle(10, 5)
    circle = Circle(5)
    print(f"矩形面积: {calculator.calculate_area(rectangle)}")
    print(f"圆形面积: {calculator.calculate_area(circle)}")
    
    # 3. 里氏替换原则示例
    print("\n3. 里氏替换原则示例:")
    def animal_move(animal):
        """动物移动"""
        animal.move()
    
    bird = Bird()
    penguin = Penguin()
    animal_move(bird)
    animal_move(penguin)
    
    # 4. 接口隔离原则示例
    print("\n4. 接口隔离原则示例:")
    human = HumanWorker()
    robot = GoodRobotWorker()
    human.work()
    human.eat()
    robot.work()
    
    # 5. 依赖倒置原则示例
    print("\n5. 依赖倒置原则示例:")
    bulb = GoodLightBulb()
    fan = Fan()
    switch = GoodSwitch(bulb)
    switch.operate(True)
    switch.operate(False)
    switch = GoodSwitch(fan)
    switch.operate(True)
    switch.operate(False)
    
    # 6. SOLID原则综合应用示例
    print("\n6. SOLID原则综合应用示例:")
    order = Order(1, [
        {"name": "商品1", "price": 100, "quantity": 2},
        {"name": "商品2", "price": 200, "quantity": 1}
    ])
    
    # 使用信用卡支付
    credit_card_processor = CreditCardProcessor()
    order_service = OrderService(credit_card_processor)
    order_service.process_order(order)
    
    # 使用PayPal支付
    paypal_processor = PayPalProcessor()
    order_service = OrderService(paypal_processor)
    order_service.process_order(order)

# 常见误区说明
# 1. 单一职责原则：一个类负责多个不相关的功能，导致代码难以维护
# 2. 开闭原则：每次添加新功能都需要修改现有代码，违反了开闭原则
# 3. 里氏替换原则：子类重写父类方法时改变了方法的行为，导致运行时错误
# 4. 接口隔离原则：创建过于庞大的接口，导致客户端依赖它不使用的方法
# 5. 依赖倒置原则：高层模块直接依赖低层模块，导致系统耦合度高

# 面试问法
# 1. 什么是SOLID原则？它包含哪些原则？
# 2. 单一职责原则的含义是什么？为什么它很重要？
# 3. 开闭原则的含义是什么？如何实现开闭原则？
# 4. 里氏替换原则的含义是什么？它有什么作用？
# 5. 接口隔离原则的含义是什么？为什么它很重要？
# 6. 依赖倒置原则的含义是什么？它与依赖注入有什么关系？
# 7. 如何在实际项目中应用SOLID原则？

# 总结
# SOLID原则是面向对象设计的五个基本原则，它们共同构成了良好的面向对象设计的基础。
# 单一职责原则要求一个类只负责一个功能，减少类的复杂度，提高代码的可维护性。
# 开闭原则要求软件实体对扩展开放，对修改关闭，使系统更容易扩展，而不需要修改现有代码。
# 里氏替换原则要求子类能够替换父类而不影响程序的正确性，保证继承关系的正确性。
# 接口隔离原则要求客户端不依赖它不使用的接口，减少客户端对不需要的接口的依赖，提高系统的灵活性。
# 依赖倒置原则要求高层模块不依赖低层模块，两者都依赖抽象，减少系统的耦合度，提高系统的可测试性和可维护性。
# 遵循SOLID原则可以提高代码的可维护性、可扩展性和可测试性，使系统更加健壮和灵活。

# 延伸学习建议
# 1. 学习设计模式，了解如何在实际项目中应用SOLID原则
# 2. 学习依赖注入框架，如Spring、Dagger等，了解如何实现依赖倒置原则
# 3. 学习领域驱动设计（DDD），了解如何在复杂业务场景中应用SOLID原则
# 4. 参与大型项目，实践SOLID原则的应用
# 5. 阅读优秀的开源项目代码，学习其SOLID原则的应用
# 6. 学习代码审查，了解如何检查SOLID原则的应用情况
# 7. 学习重构技术，了解如何将不符合SOLID原则的代码重构为符合SOLID原则的代码