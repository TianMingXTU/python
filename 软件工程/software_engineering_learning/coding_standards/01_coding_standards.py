"""
文件名: 01_coding_standards.py
主题: 编码规范

学习目标:
1. 理解命名规范的重要性和最佳实践
2. 理解函数设计原则
3. 理解类设计原则
4. 理解文件组织原则
5. 理解注释规范
6. 理解常量管理和魔法值问题

核心概念详解:
- 命名规范：为变量、函数、类等命名的规则和约定
- 函数设计原则：设计函数时应遵循的准则，如单一职责、参数数量、返回值等
- 类设计原则：设计类时应遵循的准则，如职责单一、封装、继承等
- 文件组织原则：组织代码文件的规则和约定
- 注释规范：编写注释的规则和约定
- 常量管理：管理常量的方法和最佳实践
- 魔法值问题：代码中直接使用的未命名常量，会降低代码的可读性和可维护性

相关概念:
- PEP 8：Python的官方编码风格指南
- 可读性：代码被理解的难易程度
- 可维护性：代码被修改和扩展的难易程度
- 代码一致性：代码风格的统一程度
- 代码审查：检查代码质量的过程

工程意义:
- 良好的编码规范可以提高代码的可读性和可维护性
- 统一的编码风格可以促进团队协作，减少代码冲突
- 规范的命名和注释可以减少理解代码的时间
- 合理的函数和类设计可以提高代码的可测试性和可扩展性
- 常量管理可以减少魔法值的使用，提高代码的可维护性

架构关联:
- 编码规范影响代码的整体质量和可维护性
- 良好的编码规范有助于识别和管理技术债务
- 规范的代码结构有助于理解系统架构
- 统一的编码风格有助于团队协作和代码审查

阅读建议:
- 看代码时重点关注命名、注释和代码结构
- 比较坏代码和好代码的区别
- 思考如何将这些规范应用到实际项目中
"""

# 编码规范示例

# 1. 命名规范
# 命名规范是编码规范的重要组成部分，良好的命名可以提高代码的可读性

# 错误的命名示例
class user:
    """用户类"""
    def __init__(self, name, age):
        self.name = name
        self.age = age
    
    def get_name(self):
        return self.name

# 正确的命名示例
class User:
    """用户类"""
    def __init__(self, name, age):
        self.name = name
        self.age = age
    
    def get_name(self):
        return self.name

# 变量命名示例
# 错误的变量命名
def calculate(a, b):
    """计算两个数的和"""
    result = a + b
    return result

# 正确的变量命名
def calculate(first_number, second_number):
    """计算两个数的和"""
    sum_result = first_number + second_number
    return sum_result

# 常量命名示例
# 错误的常量命名
max_users = 100

# 正确的常量命名
MAX_USERS = 100

# 2. 函数设计原则
# 函数设计应遵循单一职责、参数数量合理、返回值明确等原则

# 错误的函数设计
def process_data(data, flag):
    """处理数据
    
    Args:
        data: 数据
        flag: 标志
    
    Returns:
        处理后的数据
    """
    # 问题1：函数职责过多，既处理数据又打印结果
    # 问题2：参数含义不明确
    # 问题3：返回值类型不明确
    result = []
    for item in data:
        if flag == 1:
            result.append(item * 2)
        elif flag == 2:
            result.append(item * 3)
        else:
            result.append(item)
    print(result)
    return result

# 正确的函数设计
def multiply_data(data, multiplier):
    """将数据中的每个元素乘以指定的倍数
    
    Args:
        data: 要处理的数据列表
        multiplier: 乘数
    
    Returns:
        处理后的数据列表
    """
    # 优点1：函数职责单一，只负责数据处理
    # 优点2：参数含义明确
    # 优点3：返回值类型明确
    return [item * multiplier for item in data]

def print_data(data):
    """打印数据
    
    Args:
        data: 要打印的数据
    """
    print(data)

# 3. 类设计原则
# 类设计应遵循职责单一、封装、继承等原则

# 错误的类设计
class User:
    """用户类"""
    def __init__(self, name, age):
        self.name = name
        self.age = age
    
    def get_name(self):
        return self.name
    
    def get_age(self):
        return self.age
    
    def calculate_discount(self, order_amount):
        """计算折扣
        
        Args:
            order_amount: 订单金额
        
        Returns:
            折扣金额
        """
        # 问题：用户类不应该负责计算折扣，这违反了单一职责原则
        if self.age >= 60:
            return order_amount * 0.1
        return 0

# 正确的类设计
class User:
    """用户类"""
    def __init__(self, name, age):
        self.name = name
        self.age = age
    
    def get_name(self):
        return self.name
    
    def get_age(self):
        return self.age

class DiscountCalculator:
    """折扣计算器"""
    def calculate_discount(self, user, order_amount):
        """计算折扣
        
        Args:
            user: 用户对象
            order_amount: 订单金额
        
        Returns:
            折扣金额
        """
        # 优点：职责单一，折扣计算逻辑独立出来
        if user.get_age() >= 60:
            return order_amount * 0.1
        return 0

# 4. 文件组织原则
# 文件组织应遵循模块化、分层等原则

"""
# 错误的文件组织
# 所有代码都放在一个文件中
# main.py
class User:
    pass

class Order:
    pass

class Product:
    pass

def main():
    pass

if __name__ == "__main__":
    main()

# 正确的文件组织
# project/
#     ├── models/
#     │   ├── user.py
#     │   ├── order.py
#     │   └── product.py
#     └── main.py
"""

# 5. 注释规范
# 注释应清晰、准确、简洁

# 错误的注释
# 计算两个数的和
def add(a, b):
    return a + b

# 正确的注释
def add(first_number, second_number):
    """计算两个数的和
    
    Args:
        first_number: 第一个数
        second_number: 第二个数
    
    Returns:
        两个数的和
    """
    return first_number + second_number

# 6. 常量管理
# 常量应集中管理，避免魔法值

# 错误的常量管理
def calculate_tax(price):
    """计算税额"""
    # 问题：直接使用魔法值0.08
    return price * 0.08

# 正确的常量管理
# 常量定义
TAX_RATE = 0.08

def calculate_tax(price):
    """计算税额"""
    # 优点：使用命名常量，提高可读性和可维护性
    return price * TAX_RATE

# 7. 魔法值问题
# 魔法值是指代码中直接使用的未命名常量

# 错误的魔法值使用
def is_adult(age):
    """判断是否为成年人"""
    # 问题：直接使用魔法值18
    return age >= 18

# 正确的魔法值处理
# 常量定义
ADULT_AGE = 18

def is_adult(age):
    """判断是否为成年人"""
    # 优点：使用命名常量，提高可读性和可维护性
    return age >= ADULT_AGE

# 8. 代码风格一致性
# 代码风格应保持一致，遵循PEP 8规范

# 错误的代码风格
def calculate_sum(a,b):
    result=a+b
    return result

# 正确的代码风格
def calculate_sum(a, b):
    result = a + b
    return result

# 9. 代码可读性
# 代码应易于理解和阅读

# 错误的可读性示例
def process(data):
    r=[]
    for i in range(len(data)):
        if data[i]>0:
            r.append(data[i]*2)
    return r

# 正确的可读性示例
def process_positive_numbers(numbers):
    """处理正数，将每个正数乘以2
    
    Args:
        numbers: 数字列表
    
    Returns:
        处理后的数字列表
    """
    processed_numbers = []
    for number in numbers:
        if number > 0:
            processed_numbers.append(number * 2)
    return processed_numbers

# 10. 代码审查要点
# 代码审查时应关注以下要点：
# - 命名是否规范
# - 函数和类的职责是否单一
# - 代码是否可读性好
# - 是否有魔法值
# - 注释是否清晰
# - 代码风格是否一致

# 运行示例
if __name__ == "__main__":
    print("=== 编码规范示例 ===")
    
    # 1. 命名规范示例
    print("\n1. 命名规范示例:")
    user = User("张三", 30)
    print(f"用户名称: {user.get_name()}")
    
    # 2. 函数设计示例
    print("\n2. 函数设计示例:")
    data = [1, 2, 3, 4, 5]
    result = multiply_data(data, 2)
    print_data(result)
    
    # 3. 类设计示例
    print("\n3. 类设计示例:")
    user = User("李四", 65)
    calculator = DiscountCalculator()
    discount = calculator.calculate_discount(user, 1000)
    print(f"折扣金额: {discount}")
    
    # 4. 常量管理示例
    print("\n4. 常量管理示例:")
    price = 100
    tax = calculate_tax(price)
    print(f"税额: {tax}")
    
    # 5. 魔法值处理示例
    print("\n5. 魔法值处理示例:")
    age = 20
    print(f"是否为成年人: {is_adult(age)}")
    
    # 6. 代码可读性示例
    print("\n6. 代码可读性示例:")
    numbers = [-1, 2, -3, 4, -5]
    processed = process_positive_numbers(numbers)
    print(f"处理后的正数: {processed}")

# 常见误区说明
# 1. 忽视命名规范：使用不清晰、不一致的命名，降低代码可读性
# 2. 函数职责过多：一个函数负责多个不相关的功能，降低代码可维护性
# 3. 类设计不合理：违反单一职责原则，类的职责过多或过少
# 4. 文件组织混乱：代码文件组织不合理，难以找到和理解代码
# 5. 注释不足：缺乏必要的注释，代码难以理解
# 6. 魔法值泛滥：直接使用未命名的常量，降低代码可维护性
# 7. 代码风格不一致：代码风格不统一，影响团队协作

# 面试问法
# 1. 你在项目中遵循什么样的编码规范？
# 2. 什么是PEP 8？它包含哪些内容？
# 3. 如何提高代码的可读性？
# 4. 什么是魔法值？如何避免使用魔法值？
# 5. 函数设计应遵循哪些原则？
# 6. 类设计应遵循哪些原则？
# 7. 如何组织代码文件结构？

# 总结
# 编码规范是软件工程的重要组成部分，它直接影响代码的可读性、可维护性和可扩展性。
# 良好的命名规范可以提高代码的可读性，使代码更容易理解。
# 函数设计应遵循单一职责、参数数量合理、返回值明确等原则。
# 类设计应遵循职责单一、封装、继承等原则。
# 文件组织应遵循模块化、分层等原则，便于代码的管理和维护。
# 注释应清晰、准确、简洁，帮助理解代码。
# 常量管理可以减少魔法值的使用，提高代码的可维护性。
# 代码风格应保持一致，遵循PEP 8规范，促进团队协作。

# 延伸学习建议
# 1. 学习PEP 8规范，了解Python的官方编码风格指南
# 2. 学习代码审查工具，如flake8、pylint等，自动检查代码规范
# 3. 学习代码格式化工具，如black、autopep8等，自动格式化代码
# 4. 参与代码审查，学习他人的编码风格和最佳实践
# 5. 学习其他语言的编码规范，如Java的Google编码规范、JavaScript的Airbnb编码规范等
# 6. 阅读优秀的开源项目代码，学习其编码风格和最佳实践
# 7. 制定团队编码规范，确保团队成员遵循统一的编码风格