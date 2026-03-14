"""
文件名: 01_oop_design.py
主题: 面向对象设计

学习目标:
1. 理解封装的概念和作用
2. 理解继承的概念和使用场景
3. 理解多态的概念和实现方式
4. 理解抽象的概念和重要性
5. 理解组合优于继承的原则
6. 理解对象职责划分的方法

核心概念详解:
- 封装：将数据和行为封装在一个类中，隐藏内部实现细节，只暴露必要的接口
- 继承：一个类继承另一个类的属性和方法，实现代码复用
- 多态：不同对象对同一消息做出不同的响应
- 抽象：将具体事物的共同特征提取出来，形成抽象概念
- 组合：通过将对象作为成员变量来实现功能复用，而不是通过继承
- 对象职责划分：明确每个对象的职责，避免职责重叠

相关概念:
- 类：对象的蓝图，定义了对象的属性和方法
- 对象：类的实例，具有类定义的属性和方法
- 方法：类中定义的函数，用于实现对象的行为
- 属性：类中定义的变量，用于存储对象的状态
- 接口：类对外暴露的方法和属性
- 抽象类：不能直接实例化的类，用于定义接口和共同行为

工程意义:
- 面向对象设计可以提高代码的可维护性和可扩展性
- 封装可以保护数据的安全性，防止外部直接修改内部状态
- 继承可以实现代码复用，减少重复代码
- 多态可以提高代码的灵活性和可扩展性
- 抽象可以帮助我们更好地理解和建模复杂系统
- 组合优于继承可以避免继承带来的问题，如紧耦合、脆弱设计等

架构关联:
- 面向对象设计是软件架构的基础
- 良好的面向对象设计可以提高系统的可维护性和可扩展性
- 抽象和接口设计是架构设计的重要组成部分
- 组合优于继承是现代软件设计的重要原则

阅读建议:
- 看代码时重点关注封装、继承、多态和抽象的实现
- 比较继承和组合的使用场景
- 思考如何将这些概念应用到实际项目中
"""

# 面向对象设计示例

# 1. 封装
# 封装是将数据和行为封装在一个类中，隐藏内部实现细节，只暴露必要的接口

# 错误的封装示例
class BadUser:
    """用户类（封装不当）"""
    def __init__(self, name, age):
        # 问题：属性直接暴露，没有封装
        self.name = name
        self.age = age
    
    def get_name(self):
        return self.name
    
    def get_age(self):
        return self.age

# 正确的封装示例
class GoodUser:
    """用户类（封装良好）"""
    def __init__(self, name, age):
        # 优点：属性私有，通过方法访问
        self._name = name
        self._age = age
    
    def get_name(self):
        return self._name
    
    def set_name(self, name):
        if name:
            self._name = name
        else:
            raise ValueError("名称不能为空")
    
    def get_age(self):
        return self._age
    
    def set_age(self, age):
        if age >= 0:
            self._age = age
        else:
            raise ValueError("年龄不能为负数")

# 2. 继承
# 继承是一个类继承另一个类的属性和方法，实现代码复用

# 基类
class Animal:
    """动物基类"""
    def __init__(self, name):
        self.name = name
    
    def speak(self):
        """发出声音"""
        pass

# 派生类
class Dog(Animal):
    """狗类"""
    def speak(self):
        """发出声音"""
        return "汪汪汪"

class Cat(Animal):
    """猫类"""
    def speak(self):
        """发出声音"""
        return "喵喵喵"

# 3. 多态
# 多态是不同对象对同一消息做出不同的响应

def animal_speak(animal):
    """动物发出声音"""
    # 多态：不同的动物对象调用相同的方法，产生不同的结果
    print(f"{animal.name} 说: {animal.speak()}")

# 4. 抽象
# 抽象是将具体事物的共同特征提取出来，形成抽象概念

from abc import ABC, abstractmethod

class AbstractShape(ABC):
    """抽象形状类"""
    @abstractmethod
    def area(self):
        """计算面积"""
        pass
    
    @abstractmethod
    def perimeter(self):
        """计算周长"""
        pass

class Rectangle(AbstractShape):
    """矩形类"""
    def __init__(self, width, height):
        self.width = width
        self.height = height
    
    def area(self):
        """计算面积"""
        return self.width * self.height
    
    def perimeter(self):
        """计算周长"""
        return 2 * (self.width + self.height)

class Circle(AbstractShape):
    """圆形类"""
    def __init__(self, radius):
        self.radius = radius
    
    def area(self):
        """计算面积"""
        import math
        return math.pi * self.radius ** 2
    
    def perimeter(self):
        """计算周长"""
        import math
        return 2 * math.pi * self.radius

# 5. 组合优于继承
# 组合是通过将对象作为成员变量来实现功能复用，而不是通过继承

# 错误的继承示例
class BadCar:
    """汽车类（继承不当）"""
    def __init__(self, engine_type, tire_type):
        self.engine_type = engine_type
        self.tire_type = tire_type
    
    def start(self):
        return f"使用{self.engine_type}引擎启动"
    
    def drive(self):
        return f"使用{self.tire_type}轮胎行驶"

# 正确的组合示例
class Engine:
    """引擎类"""
    def __init__(self, engine_type):
        self.engine_type = engine_type
    
    def start(self):
        return f"使用{self.engine_type}引擎启动"

class Tire:
    """轮胎类"""
    def __init__(self, tire_type):
        self.tire_type = tire_type
    
    def drive(self):
        return f"使用{self.tire_type}轮胎行驶"

class GoodCar:
    """汽车类（组合良好）"""
    def __init__(self, engine, tire):
        # 优点：通过组合实现功能复用，更加灵活
        self.engine = engine
        self.tire = tire
    
    def start(self):
        return self.engine.start()
    
    def drive(self):
        return self.tire.drive()

# 6. 对象职责划分
# 对象职责划分是明确每个对象的职责，避免职责重叠

# 错误的职责划分示例
class BadOrder:
    """订单类（职责过多）"""
    def __init__(self, order_id, customer_name, items):
        self.order_id = order_id
        self.customer_name = customer_name
        self.items = items
    
    def calculate_total(self):
        """计算订单总额"""
        total = 0
        for item in self.items:
            total += item['price'] * item['quantity']
        return total
    
    def generate_invoice(self):
        """生成发票"""
        total = self.calculate_total()
        invoice = f"订单号: {self.order_id}\n"
        invoice += f"客户: {self.customer_name}\n"
        invoice += "商品:\n"
        for item in self.items:
            invoice += f"{item['name']}: {item['price']} x {item['quantity']}\n"
        invoice += f"总计: {total}\n"
        return invoice
    
    def send_email(self, email):
        """发送邮件"""
        # 问题：订单类不应该负责发送邮件，这违反了单一职责原则
        invoice = self.generate_invoice()
        print(f"发送邮件到 {email}\n{invoice}")

# 正确的职责划分示例
class Order:
    """订单类"""
    def __init__(self, order_id, customer_name, items):
        self.order_id = order_id
        self.customer_name = customer_name
        self.items = items
    
    def calculate_total(self):
        """计算订单总额"""
        total = 0
        for item in self.items:
            total += item['price'] * item['quantity']
        return total

class InvoiceGenerator:
    """发票生成器"""
    def generate_invoice(self, order):
        """生成发票"""
        total = order.calculate_total()
        invoice = f"订单号: {order.order_id}\n"
        invoice += f"客户: {order.customer_name}\n"
        invoice += "商品:\n"
        for item in order.items:
            invoice += f"{item['name']}: {item['price']} x {item['quantity']}\n"
        invoice += f"总计: {total}\n"
        return invoice

class EmailService:
    """邮件服务"""
    def send_email(self, email, content):
        """发送邮件"""
        # 优点：职责单一，邮件发送逻辑独立出来
        print(f"发送邮件到 {email}\n{content}")

# 7. 面向对象设计的最佳实践
# 1. 封装数据，隐藏实现细节
# 2. 合理使用继承，避免过度继承
# 3. 利用多态提高代码的灵活性
# 4. 使用抽象类和接口定义规范
# 5. 优先使用组合而不是继承
# 6. 明确对象职责，遵循单一职责原则

# 运行示例
if __name__ == "__main__":
    print("=== 面向对象设计示例 ===")
    
    # 1. 封装示例
    print("\n1. 封装示例:")
    user = GoodUser("张三", 30)
    print(f"用户名: {user.get_name()}")
    print(f"年龄: {user.get_age()}")
    user.set_name("李四")
    user.set_age(35)
    print(f"更新后用户名: {user.get_name()}")
    print(f"更新后年龄: {user.get_age()}")
    
    # 2. 继承和多态示例
    print("\n2. 继承和多态示例:")
    dog = Dog("旺财")
    cat = Cat("咪咪")
    animal_speak(dog)
    animal_speak(cat)
    
    # 3. 抽象示例
    print("\n3. 抽象示例:")
    rectangle = Rectangle(10, 5)
    circle = Circle(5)
    print(f"矩形面积: {rectangle.area()}")
    print(f"矩形周长: {rectangle.perimeter()}")
    print(f"圆形面积: {circle.area()}")
    print(f"圆形周长: {circle.perimeter()}")
    
    # 4. 组合示例
    print("\n4. 组合示例:")
    engine = Engine("汽油")
    tire = Tire("橡胶")
    car = GoodCar(engine, tire)
    print(car.start())
    print(car.drive())
    
    # 5. 职责划分示例
    print("\n5. 职责划分示例:")
    order = Order(1, "王五", [
        {"name": "商品1", "price": 100, "quantity": 2},
        {"name": "商品2", "price": 200, "quantity": 1}
    ])
    invoice_generator = InvoiceGenerator()
    email_service = EmailService()
    invoice = invoice_generator.generate_invoice(order)
    email_service.send_email("wangwu@example.com", invoice)

# 常见误区说明
# 1. 过度使用继承：继承层次过深，导致代码难以理解和维护
# 2. 封装不当：直接暴露属性，没有通过方法访问和修改
# 3. 职责不清：一个类负责多个不相关的功能，违反单一职责原则
# 4. 忽视抽象：没有使用抽象类和接口，导致代码耦合度高
# 5. 滥用多态：在不适合的场景下使用多态，增加代码复杂度
# 6. 忽视组合：过度依赖继承，而不是使用组合来实现功能复用

# 面试问法
# 1. 什么是面向对象编程？它有哪些核心特性？
# 2. 什么是封装？它有什么作用？
# 3. 什么是继承？它有什么优缺点？
# 4. 什么是多态？它是如何实现的？
# 5. 什么是抽象？它在面向对象设计中的作用是什么？
# 6. 为什么说组合优于继承？
# 7. 如何划分对象的职责？

# 总结
# 面向对象设计是一种编程范式，它将数据和行为封装在对象中，通过继承、多态和抽象等机制实现代码复用和灵活性。
# 封装可以保护数据的安全性，隐藏内部实现细节，只暴露必要的接口。
# 继承可以实现代码复用，减少重复代码，但过度使用会导致代码难以理解和维护。
# 多态可以提高代码的灵活性和可扩展性，不同对象对同一消息做出不同的响应。
# 抽象可以帮助我们更好地理解和建模复杂系统，定义接口和共同行为。
# 组合优于继承是现代软件设计的重要原则，它可以避免继承带来的问题，如紧耦合、脆弱设计等。
# 明确对象职责，遵循单一职责原则，可以提高代码的可维护性和可扩展性。

# 延伸学习建议
# 1. 学习设计模式，如工厂模式、单例模式、观察者模式等
# 2. 学习SOLID原则，理解面向对象设计的基本原则
# 3. 学习领域驱动设计（DDD），了解如何在复杂业务场景中应用面向对象设计
# 4. 学习UML建模，掌握面向对象设计的可视化方法
# 5. 参与大型项目，实践面向对象设计的最佳实践
# 6. 阅读优秀的开源项目代码，学习其面向对象设计的方法
# 7. 学习面向对象分析与设计（OOAD），掌握系统分析和设计的方法