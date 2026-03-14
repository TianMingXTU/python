"""
文件名: 01_design_patterns.py
主题: 设计模式

学习目标:
1. 理解创建型模式：Factory、Builder、Singleton
2. 理解结构型模式：Adapter、Decorator、Facade
3. 理解行为型模式：Strategy、Observer、Command
4. 理解每种设计模式的适用场景和优缺点
5. 理解如何在实际项目中应用设计模式

核心概念详解:
- 创建型模式：用于创建对象的设计模式，关注对象的创建过程
- 结构型模式：用于组织对象和类的设计模式，关注对象之间的组合关系
- 行为型模式：用于对象之间通信的设计模式，关注对象之间的交互
- Factory模式：定义一个创建对象的接口，让子类决定实例化哪一个类
- Builder模式：将复杂对象的构建过程与表示分离
- Singleton模式：确保一个类只有一个实例，并提供一个全局访问点
- Adapter模式：将一个类的接口转换成客户端期望的另一个接口
- Decorator模式：动态地给对象添加额外的职责
- Facade模式：为子系统中的一组接口提供一个统一的接口
- Strategy模式：定义一系列算法，将它们封装起来，并使它们可以相互替换
- Observer模式：定义对象之间的一对多依赖关系，当一个对象状态改变时，所有依赖它的对象都会收到通知
- Command模式：将一个请求封装为一个对象，从而使你可以用不同的请求对客户进行参数化

相关概念:
- 设计模式：在软件设计中，针对特定问题的解决方案
- 模式语言：描述设计模式的系统化方法
- 反模式：不良的设计模式，应该避免使用
- 重构：改进代码结构而不改变其行为

工程意义:
- 设计模式提供了经过验证的解决方案，可以提高代码的可维护性和可扩展性
- 设计模式可以促进团队协作，使代码更加一致和可理解
- 设计模式可以减少重复代码，提高代码的复用性
- 设计模式可以帮助解决复杂的设计问题

架构关联:
- 设计模式是软件架构的重要组成部分
- 合理使用设计模式可以提高系统的可维护性和可扩展性
- 设计模式可以帮助实现SOLID原则
- 设计模式可以促进系统的模块化和组件化

阅读建议:
- 看代码时重点关注每种设计模式的实现和使用场景
- 思考如何将这些设计模式应用到实际项目中
- 理解每种设计模式的优缺点
"""

# 设计模式示例

# 1. 创建型模式

## 1.1 Factory模式
# Factory模式：定义一个创建对象的接口，让子类决定实例化哪一个类

from abc import ABC, abstractmethod

class Animal(ABC):
    """动物抽象类"""
    @abstractmethod
    def speak(self):
        """发出声音"""
        pass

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

class AnimalFactory:
    """动物工厂类"""
    def create_animal(self, animal_type):
        """创建动物
        
        Args:
            animal_type: 动物类型
        
        Returns:
            动物对象
        """
        if animal_type == "dog":
            return Dog()
        elif animal_type == "cat":
            return Cat()
        else:
            raise ValueError(f"不支持的动物类型: {animal_type}")

## 1.2 Builder模式
# Builder模式：将复杂对象的构建过程与表示分离

class Computer:
    """电脑类"""
    def __init__(self):
        self.cpu = None
        self.memory = None
        self.hard_disk = None
        self.gpu = None
    
    def __str__(self):
        return f"电脑配置：CPU={self.cpu}, 内存={self.memory}, 硬盘={self.hard_disk}, GPU={self.gpu}"

class ComputerBuilder(ABC):
    """电脑构建器抽象类"""
    @abstractmethod
    def build_cpu(self):
        """构建CPU"""
        pass
    
    @abstractmethod
    def build_memory(self):
        """构建内存"""
        pass
    
    @abstractmethod
    def build_hard_disk(self):
        """构建硬盘"""
        pass
    
    @abstractmethod
    def build_gpu(self):
        """构建GPU"""
        pass
    
    @abstractmethod
    def get_computer(self):
        """获取电脑"""
        pass

class GamingComputerBuilder(ComputerBuilder):
    """游戏电脑构建器"""
    def __init__(self):
        self.computer = Computer()
    
    def build_cpu(self):
        """构建CPU"""
        self.computer.cpu = "Intel Core i9"
    
    def build_memory(self):
        """构建内存"""
        self.computer.memory = "32GB"
    
    def build_hard_disk(self):
        """构建硬盘"""
        self.computer.hard_disk = "1TB SSD"
    
    def build_gpu(self):
        """构建GPU"""
        self.computer.gpu = "NVIDIA RTX 3080"
    
    def get_computer(self):
        """获取电脑"""
        return self.computer

class OfficeComputerBuilder(ComputerBuilder):
    """办公电脑构建器"""
    def __init__(self):
        self.computer = Computer()
    
    def build_cpu(self):
        """构建CPU"""
        self.computer.cpu = "Intel Core i5"
    
    def build_memory(self):
        """构建内存"""
        self.computer.memory = "16GB"
    
    def build_hard_disk(self):
        """构建硬盘"""
        self.computer.hard_disk = "512GB SSD"
    
    def build_gpu(self):
        """构建GPU"""
        self.computer.gpu = "集成显卡"
    
    def get_computer(self):
        """获取电脑"""
        return self.computer

class Director:
    """导演类"""
    def __init__(self, builder):
        self.builder = builder
    
    def construct_computer(self):
        """构建电脑"""
        self.builder.build_cpu()
        self.builder.build_memory()
        self.builder.build_hard_disk()
        self.builder.build_gpu()
        return self.builder.get_computer()

## 1.3 Singleton模式
# Singleton模式：确保一个类只有一个实例，并提供一个全局访问点

class Singleton:
    """单例类"""
    _instance = None
    
    def __new__(cls):
        """创建实例"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化"""
        self.value = None
    
    def set_value(self, value):
        """设置值"""
        self.value = value
    
    def get_value(self):
        """获取值"""
        return self.value

# 2. 结构型模式

## 2.1 Adapter模式
# Adapter模式：将一个类的接口转换成客户端期望的另一个接口

class EuropeanSocket:
    """欧洲插座"""
    def voltage(self):
        """电压"""
        return 230
    
    def live(self):
        """火线"""
        return "L"
    
    def neutral(self):
        """零线"""
        return "N"
    
    def earth(self):
        """地线"""
        return "E"

class AmericanSocket:
    """美国插座"""
    def voltage(self):
        """电压"""
        return 110
    
    def live(self):
        """火线"""
        return "火线"
    
    def neutral(self):
        """零线"""
        return "零线"

class SocketAdapter:
    """插座适配器"""
    def __init__(self, socket):
        self.socket = socket
    
    def voltage(self):
        """电压"""
        return self.socket.voltage()
    
    def live(self):
        """火线"""
        return self.socket.live()
    
    def neutral(self):
        """零线"""
        return self.socket.neutral()
    
    def earth(self):
        """地线"""
        if hasattr(self.socket, 'earth'):
            return self.socket.earth()
        return "无地线"

## 2.2 Decorator模式
# Decorator模式：动态地给对象添加额外的职责

class Coffee(ABC):
    """咖啡抽象类"""
    @abstractmethod
    def cost(self):
        """成本"""
        pass
    
    @abstractmethod
    def description(self):
        """描述"""
        pass

class SimpleCoffee(Coffee):
    """简单咖啡"""
    def cost(self):
        """成本"""
        return 5
    
    def description(self):
        """描述"""
        return "简单咖啡"

class CoffeeDecorator(Coffee):
    """咖啡装饰器抽象类"""
    def __init__(self, coffee):
        self.coffee = coffee
    
    def cost(self):
        """成本"""
        return self.coffee.cost()
    
    def description(self):
        """描述"""
        return self.coffee.description()

class MilkDecorator(CoffeeDecorator):
    """牛奶装饰器"""
    def cost(self):
        """成本"""
        return self.coffee.cost() + 2
    
    def description(self):
        """描述"""
        return self.coffee.description() + " + 牛奶"

class SugarDecorator(CoffeeDecorator):
    """糖装饰器"""
    def cost(self):
        """成本"""
        return self.coffee.cost() + 1
    
    def description(self):
        """描述"""
        return self.coffee.description() + " + 糖"

## 2.3 Facade模式
# Facade模式：为子系统中的一组接口提供一个统一的接口

class CPU:
    """CPU类"""
    def process(self):
        """处理"""
        print("CPU处理数据")

class Memory:
    """内存类"""
    def load(self):
        """加载"""
        print("内存加载数据")

class HardDisk:
    """硬盘类"""
    def read(self):
        """读取"""
        print("硬盘读取数据")

class ComputerFacade:
    """电脑外观类"""
    def __init__(self):
        self.cpu = CPU()
        self.memory = Memory()
        self.hard_disk = HardDisk()
    
    def start(self):
        """启动电脑"""
        print("启动电脑...")
        self.hard_disk.read()
        self.memory.load()
        self.cpu.process()
        print("电脑启动完成")

# 3. 行为型模式

## 3.1 Strategy模式
# Strategy模式：定义一系列算法，将它们封装起来，并使它们可以相互替换

class PaymentStrategy(ABC):
    """支付策略抽象类"""
    @abstractmethod
    def pay(self, amount):
        """支付
        
        Args:
            amount: 金额
        """
        pass

class CreditCardPayment(PaymentStrategy):
    """信用卡支付"""
    def __init__(self, card_number, expiry_date, cvv):
        self.card_number = card_number
        self.expiry_date = expiry_date
        self.cvv = cvv
    
    def pay(self, amount):
        """支付
        
        Args:
            amount: 金额
        """
        print(f"使用信用卡支付 {amount} 元")
        print(f"卡号: {self.card_number}")
        print(f"过期日期: {self.expiry_date}")
        print(f"CVV: {self.cvv}")

class PayPalPayment(PaymentStrategy):
    """PayPal支付"""
    def __init__(self, email):
        self.email = email
    
    def pay(self, amount):
        """支付
        
        Args:
            amount: 金额
        """
        print(f"使用PayPal支付 {amount} 元")
        print(f"邮箱: {self.email}")

class ShoppingCart:
    """购物车类"""
    def __init__(self):
        self.items = []
        self.payment_strategy = None
    
    def add_item(self, item, price):
        """添加商品
        
        Args:
            item: 商品
            price: 价格
        """
        self.items.append((item, price))
    
    def set_payment_strategy(self, payment_strategy):
        """设置支付策略
        
        Args:
            payment_strategy: 支付策略
        """
        self.payment_strategy = payment_strategy
    
    def calculate_total(self):
        """计算总金额"""
        total = 0
        for item, price in self.items:
            total += price
        return total
    
    def checkout(self):
        """结账"""
        total = self.calculate_total()
        if self.payment_strategy:
            self.payment_strategy.pay(total)
        else:
            print("请设置支付策略")

## 3.2 Observer模式
# Observer模式：定义对象之间的一对多依赖关系，当一个对象状态改变时，所有依赖它的对象都会收到通知

class Observer(ABC):
    """观察者抽象类"""
    @abstractmethod
    def update(self, subject):
        """更新
        
        Args:
            subject: 主题
        """
        pass

class Subject:
    """主题类"""
    def __init__(self):
        self.observers = []
        self.state = None
    
    def attach(self, observer):
        """添加观察者
        
        Args:
            observer: 观察者
        """
        if observer not in self.observers:
            self.observers.append(observer)
    
    def detach(self, observer):
        """移除观察者
        
        Args:
            observer: 观察者
        """
        if observer in self.observers:
            self.observers.remove(observer)
    
    def notify(self):
        """通知观察者"""
        for observer in self.observers:
            observer.update(self)
    
    def set_state(self, state):
        """设置状态
        
        Args:
            state: 状态
        """
        self.state = state
        self.notify()
    
    def get_state(self):
        """获取状态"""
        return self.state

class ConcreteObserver1(Observer):
    """具体观察者1"""
    def update(self, subject):
        """更新
        
        Args:
            subject: 主题
        """
        print(f"观察者1收到通知，状态为: {subject.get_state()}")

class ConcreteObserver2(Observer):
    """具体观察者2"""
    def update(self, subject):
        """更新
        
        Args:
            subject: 主题
        """
        print(f"观察者2收到通知，状态为: {subject.get_state()}")

## 3.3 Command模式
# Command模式：将一个请求封装为一个对象，从而使你可以用不同的请求对客户进行参数化

class Command(ABC):
    """命令抽象类"""
    @abstractmethod
    def execute(self):
        """执行"""
        pass

class Light:
    """电灯类"""
    def turn_on(self):
        """打开"""
        print("电灯打开了")
    
    def turn_off(self):
        """关闭"""
        print("电灯关闭了")

class TurnOnCommand(Command):
    """打开命令"""
    def __init__(self, light):
        self.light = light
    
    def execute(self):
        """执行"""
        self.light.turn_on()

class TurnOffCommand(Command):
    """关闭命令"""
    def __init__(self, light):
        self.light = light
    
    def execute(self):
        """执行"""
        self.light.turn_off()

class RemoteControl:
    """遥控器类"""
    def __init__(self):
        self.commands = {}
    
    def set_command(self, button, command):
        """设置命令
        
        Args:
            button: 按钮
            command: 命令
        """
        self.commands[button] = command
    
    def press_button(self, button):
        """按下按钮
        
        Args:
            button: 按钮
        """
        if button in self.commands:
            self.commands[button].execute()
        else:
            print("无效的按钮")

# 运行示例
if __name__ == "__main__":
    print("=== 设计模式示例 ===")
    
    # 1. 创建型模式
    print("\n1. 创建型模式:")
    
    # 1.1 Factory模式
    print("\n1.1 Factory模式:")
    factory = AnimalFactory()
    dog = factory.create_animal("dog")
    cat = factory.create_animal("cat")
    print(f"狗说: {dog.speak()}")
    print(f"猫说: {cat.speak()}")
    
    # 1.2 Builder模式
    print("\n1.2 Builder模式:")
    gaming_builder = GamingComputerBuilder()
    office_builder = OfficeComputerBuilder()
    
    director = Director(gaming_builder)
    gaming_computer = director.construct_computer()
    print(f"游戏电脑: {gaming_computer}")
    
    director = Director(office_builder)
    office_computer = director.construct_computer()
    print(f"办公电脑: {office_computer}")
    
    # 1.3 Singleton模式
    print("\n1.3 Singleton模式:")
    singleton1 = Singleton()
    singleton2 = Singleton()
    singleton1.set_value(42)
    print(f"singleton1的值: {singleton1.get_value()}")
    print(f"singleton2的值: {singleton2.get_value()}")
    print(f"singleton1和singleton2是否是同一个对象: {singleton1 is singleton2}")
    
    # 2. 结构型模式
    print("\n2. 结构型模式:")
    
    # 2.1 Adapter模式
    print("\n2.1 Adapter模式:")
    european_socket = EuropeanSocket()
    american_socket = AmericanSocket()
    
    european_adapter = SocketAdapter(european_socket)
    american_adapter = SocketAdapter(american_socket)
    
    print(f"欧洲插座电压: {european_adapter.voltage()}")
    print(f"欧洲插座火线: {european_adapter.live()}")
    print(f"欧洲插座零线: {european_adapter.neutral()}")
    print(f"欧洲插座地线: {european_adapter.earth()}")
    
    print(f"美国插座电压: {american_adapter.voltage()}")
    print(f"美国插座火线: {american_adapter.live()}")
    print(f"美国插座零线: {american_adapter.neutral()}")
    print(f"美国插座地线: {american_adapter.earth()}")
    
    # 2.2 Decorator模式
    print("\n2.2 Decorator模式:")
    coffee = SimpleCoffee()
    print(f"{coffee.description()} 的成本: {coffee.cost()} 元")
    
    coffee_with_milk = MilkDecorator(coffee)
    print(f"{coffee_with_milk.description()} 的成本: {coffee_with_milk.cost()} 元")
    
    coffee_with_milk_and_sugar = SugarDecorator(coffee_with_milk)
    print(f"{coffee_with_milk_and_sugar.description()} 的成本: {coffee_with_milk_and_sugar.cost()} 元")
    
    # 2.3 Facade模式
    print("\n2.3 Facade模式:")
    computer = ComputerFacade()
    computer.start()
    
    # 3. 行为型模式
    print("\n3. 行为型模式:")
    
    # 3.1 Strategy模式
    print("\n3.1 Strategy模式:")
    cart = ShoppingCart()
    cart.add_item("商品1", 100)
    cart.add_item("商品2", 200)
    
    # 使用信用卡支付
    credit_card = CreditCardPayment("1234-5678-9012-3456", "12/25", "123")
    cart.set_payment_strategy(credit_card)
    cart.checkout()
    
    # 使用PayPal支付
    paypal = PayPalPayment("user@example.com")
    cart.set_payment_strategy(paypal)
    cart.checkout()
    
    # 3.2 Observer模式
    print("\n3.2 Observer模式:")
    subject = Subject()
    observer1 = ConcreteObserver1()
    observer2 = ConcreteObserver2()
    
    subject.attach(observer1)
    subject.attach(observer2)
    
    subject.set_state("状态1")
    subject.set_state("状态2")
    
    subject.detach(observer1)
    subject.set_state("状态3")
    
    # 3.3 Command模式
    print("\n3.3 Command模式:")
    light = Light()
    turn_on = TurnOnCommand(light)
    turn_off = TurnOffCommand(light)
    
    remote = RemoteControl()
    remote.set_command("开", turn_on)
    remote.set_command("关", turn_off)
    
    remote.press_button("开")
    remote.press_button("关")

# 常见误区说明
# 1. 过度使用设计模式：为了使用设计模式而使用设计模式，导致代码不必要地复杂
# 2. 选择错误的设计模式：在不适合的场景下使用设计模式
# 3. 设计模式滥用：将设计模式应用到简单问题上，增加了不必要的复杂性
# 4. 不理解设计模式的本质：只知道设计模式的实现，不理解其背后的设计思想
# 5. 忽视设计模式的优缺点：只看到设计模式的优点，忽视其缺点

# 面试问法
# 1. 什么是设计模式？它有哪些分类？
# 2. 请解释Factory模式的工作原理和使用场景
# 3. 请解释Builder模式的工作原理和使用场景
# 4. 请解释Singleton模式的工作原理和使用场景
# 5. 请解释Adapter模式的工作原理和使用场景
# 6. 请解释Decorator模式的工作原理和使用场景
# 7. 请解释Facade模式的工作原理和使用场景
# 8. 请解释Strategy模式的工作原理和使用场景
# 9. 请解释Observer模式的工作原理和使用场景
# 10. 请解释Command模式的工作原理和使用场景

# 总结
# 设计模式是软件设计中针对特定问题的解决方案，它们提供了经过验证的设计思路和实现方法。
# 创建型模式关注对象的创建过程，包括Factory、Builder和Singleton模式。
# 结构型模式关注对象之间的组合关系，包括Adapter、Decorator和Facade模式。
# 行为型模式关注对象之间的交互，包括Strategy、Observer和Command模式。
# 合理使用设计模式可以提高代码的可维护性、可扩展性和可复用性。
# 但是，设计模式也不是万能的，需要根据具体情况选择合适的设计模式。
# 过度使用设计模式会导致代码不必要地复杂，应该在需要时才使用。

# 延伸学习建议
# 1. 学习更多设计模式，如Prototype、Bridge、Composite、Flyweight等
# 2. 学习设计模式的组合使用，如何在一个系统中同时使用多种设计模式
# 3. 学习设计模式在不同编程语言中的实现方式
# 4. 参与大型项目，实践设计模式的应用
# 5. 阅读优秀的开源项目代码，学习其设计模式的应用
# 6. 学习领域驱动设计（DDD），了解如何在复杂业务场景中应用设计模式
# 7. 学习重构技术，了解如何将不符合设计模式的代码重构为符合设计模式的代码