"""
文件名: 01_software_engineering_basics.py
主题: 软件工程基础思想

学习目标:
1. 理解软件工程是什么
2. 理解软件开发生命周期（SDLC）
3. 理解软件质量属性
4. 理解软件复杂度管理
5. 理解技术债务的概念
6. 理解可维护性、可扩展性、可测试性的重要性

核心概念详解:
- 软件工程：应用系统的、规范的、可量化的方法来开发、运行和维护软件
- 软件开发生命周期：软件从概念到退役的全过程，包括需求分析、设计、实现、测试、部署和维护
- 软件质量属性：衡量软件系统质量的特性，如可靠性、安全性、性能、可维护性等
- 软件复杂度：软件系统的复杂程度，包括代码复杂度、架构复杂度、业务逻辑复杂度等
- 技术债务：软件开发过程中为了快速交付而采取的短期解决方案，可能在未来需要额外的工作来修复
- 可维护性：软件系统能够被理解、修改和扩展的程度
- 可扩展性：软件系统能够适应未来需求变化的能力
- 可测试性：软件系统能够被有效地测试的程度

相关概念:
- 瀑布模型：一种传统的软件开发生命周期模型，按顺序执行各个阶段
- 敏捷开发：一种迭代的软件开发方法，强调团队协作、持续交付和响应变化
- DevOps：一种将开发和运维结合的实践，旨在缩短开发周期并提高软件质量
- 代码质量：代码的可维护性、可读性、可靠性等特性
- 软件架构：软件系统的基本结构，包括组件、它们之间的关系以及设计原则

工程意义:
- 软件工程提供了一套系统化的方法，帮助开发团队更有效地构建和维护软件系统
- 良好的软件工程实践可以提高软件质量，减少开发和维护成本
- 软件工程思想有助于管理软件复杂度，特别是在大型系统中
- 技术债务的识别和管理对于软件系统的长期健康至关重要

架构关联:
- 软件工程思想影响系统的整体架构设计
- 软件质量属性是架构设计的重要考虑因素
- 复杂度管理是架构设计的核心挑战之一
- 技术债务的积累会影响架构的演进能力

阅读建议:
- 看代码时重点关注好的代码示例和坏的代码示例的区别
- 运行代码时观察不同实现方式的效果
- 思考如何将这些概念应用到实际项目中
"""

# 软件工程基础思想示例

# 1. 软件工程是什么
# 软件工程是应用系统的、规范的、可量化的方法来开发、运行和维护软件
# 它不仅关注代码实现，还关注整个软件生命周期的管理

# 2. 软件开发生命周期（SDLC）示例
# 以下是一个简化的SDLC示例，展示了从需求分析到维护的过程

def software_development_lifecycle():
    """
    软件开发生命周期示例
    """
    print("1. 需求分析：收集和分析用户需求")
    print("2. 设计：设计软件架构和详细设计")
    print("3. 实现：编写代码")
    print("4. 测试：测试软件功能和性能")
    print("5. 部署：将软件部署到生产环境")
    print("6. 维护：修复bug和添加新功能")

# 3. 软件质量属性示例
# 以下是软件质量属性的示例，展示了如何评估软件质量

def evaluate_software_quality():
    """
    软件质量属性评估示例
    """
    quality_attributes = {
        "可靠性": "系统在规定条件下和规定时间内完成规定功能的能力",
        "安全性": "系统保护信息和数据的能力",
        "性能": "系统在特定负载下的响应时间和吞吐量",
        "可维护性": "系统能够被理解、修改和扩展的程度",
        "可扩展性": "系统能够适应未来需求变化的能力",
        "可测试性": "系统能够被有效地测试的程度",
        "可用性": "系统能够正常运行的时间比例"
    }
    
    for attribute, description in quality_attributes.items():
        print(f"{attribute}: {description}")

# 4. 软件复杂度管理示例
# 以下是一个坏的代码示例，展示了高复杂度的问题

def bad_complexity_example():
    """
    坏的代码示例：高复杂度
    """
    # 问题1：函数过长，职责过多
    # 问题2：嵌套层次过深
    # 问题3：变量命名不清晰
    # 问题4：缺少注释
    # 问题5：逻辑混乱
    def process_data(data):
        result = []
        for i in range(len(data)):
            if data[i] > 0:
                if data[i] % 2 == 0:
                    temp = data[i] * 2
                    if temp > 100:
                        result.append(temp)
                    else:
                        result.append(temp + 10)
                else:
                    temp = data[i] * 3
                    if temp > 150:
                        result.append(temp)
                    else:
                        result.append(temp + 5)
            else:
                result.append(0)
        return result
    
    # 测试代码
    data = [1, 2, 3, 4, 5, -1, -2]
    print("处理前的数据:", data)
    print("处理后的数据:", process_data(data))

# 5. 技术债务示例
# 以下是一个技术债务的示例，展示了为了快速交付而采取的短期解决方案

def technical_debt_example():
    """
    技术债务示例
    """
    # 问题1：硬编码值（魔法数字）
    # 问题2：重复代码
    # 问题3：缺少错误处理
    # 问题4：使用了过时的库
    
    # 示例1：硬编码值
    def calculate_discount(price):
        # 魔法数字：0.1表示10%的折扣
        return price * (1 - 0.1)
    
    # 示例2：重复代码
    def process_order(order):
        # 处理订单逻辑
        print(f"处理订单: {order['id']}")
        # 计算折扣
        discount = order['price'] * (1 - 0.1)
        print(f"折扣后价格: {discount}")
    
    # 示例3：缺少错误处理
    def parse_json(json_string):
        import json
        return json.loads(json_string)
    
    # 测试代码
    order = {"id": 1, "price": 100}
    process_order(order)
    print("折扣价格:", calculate_discount(100))

# 6. 可维护性、可扩展性、可测试性示例
# 以下是一个好的代码示例，展示了如何提高可维护性、可扩展性和可测试性

def good_practices_example():
    """
    好的代码示例：提高可维护性、可扩展性和可测试性
    """
    # 1. 常量定义
    DISCOUNT_RATE = 0.1
    
    # 2. 函数职责单一
    def calculate_discount(price, discount_rate=DISCOUNT_RATE):
        """计算折扣价格"""
        return price * (1 - discount_rate)
    
    # 3. 错误处理
    def parse_json(json_string):
        """解析JSON字符串"""
        import json
        try:
            return json.loads(json_string)
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            return None
    
    # 4. 模块化设计
    class OrderProcessor:
        """订单处理器"""
        def __init__(self, discount_rate=DISCOUNT_RATE):
            self.discount_rate = discount_rate
        
        def process_order(self, order):
            """处理订单"""
            print(f"处理订单: {order['id']}")
            discount_price = calculate_discount(order['price'], self.discount_rate)
            print(f"折扣后价格: {discount_price}")
            return discount_price
    
    # 5. 可测试性设计
    def test_calculate_discount():
        """测试折扣计算函数"""
        assert calculate_discount(100) == 90
        assert calculate_discount(100, 0.2) == 80
        print("测试通过")
    
    # 测试代码
    order = {"id": 1, "price": 100}
    processor = OrderProcessor()
    processor.process_order(order)
    test_calculate_discount()

# 7. 工程化重构示例
# 以下是一个重构示例，展示了如何将坏代码重构为好代码

def refactoring_example():
    """
    工程化重构示例
    """
    # 重构前：高复杂度的代码
    def bad_process_data(data):
        result = []
        for i in range(len(data)):
            if data[i] > 0:
                if data[i] % 2 == 0:
                    temp = data[i] * 2
                    if temp > 100:
                        result.append(temp)
                    else:
                        result.append(temp + 10)
                else:
                    temp = data[i] * 3
                    if temp > 150:
                        result.append(temp)
                    else:
                        result.append(temp + 5)
            else:
                result.append(0)
        return result
    
    # 重构后：低复杂度的代码
    def process_positive_even_number(num):
        """处理正偶数"""
        temp = num * 2
        return temp if temp > 100 else temp + 10
    
    def process_positive_odd_number(num):
        """处理正奇数"""
        temp = num * 3
        return temp if temp > 150 else temp + 5
    
    def good_process_data(data):
        """处理数据"""
        result = []
        for num in data:
            if num > 0:
                if num % 2 == 0:
                    result.append(process_positive_even_number(num))
                else:
                    result.append(process_positive_odd_number(num))
            else:
                result.append(0)
        return result
    
    # 测试代码
    data = [1, 2, 3, 4, 5, -1, -2]
    print("处理前的数据:", data)
    print("重构前处理结果:", bad_process_data(data))
    print("重构后处理结果:", good_process_data(data))

# 运行示例
if __name__ == "__main__":
    print("=== 软件工程基础思想示例 ===")
    print("\n1. 软件开发生命周期:")
    software_development_lifecycle()
    
    print("\n2. 软件质量属性:")
    evaluate_software_quality()
    
    print("\n3. 坏的代码示例（高复杂度）:")
    bad_complexity_example()
    
    print("\n4. 技术债务示例:")
    technical_debt_example()
    
    print("\n5. 好的代码示例（可维护性、可扩展性、可测试性）:")
    good_practices_example()
    
    print("\n6. 工程化重构示例:")
    refactoring_example()

# 常见误区说明
# 1. 认为软件工程只是关于编码：实际上，软件工程涉及整个软件生命周期的管理
# 2. 忽视软件质量属性：只关注功能实现，忽视可靠性、安全性等质量属性
# 3. 容忍高复杂度：认为复杂的代码是不可避免的，不积极进行重构
# 4. 积累技术债务：为了快速交付而牺牲代码质量，长期来看会增加维护成本
# 5. 忽视可测试性：编写难以测试的代码，增加了测试成本和风险

# 面试问法
# 1. 什么是软件工程？它与单纯的编码有什么区别？
# 2. 软件开发生命周期有哪些阶段？每个阶段的主要任务是什么？
# 3. 软件质量属性包括哪些？如何评估软件质量？
# 4. 什么是技术债务？如何识别和管理技术债务？
# 5. 如何提高软件的可维护性、可扩展性和可测试性？
# 6. 如何管理软件复杂度？
# 7. 你在项目中是如何应用软件工程原则的？

# 总结
# 软件工程是一门综合性学科，它提供了一套系统化的方法来开发、运行和维护软件。
# 软件开发生命周期包括需求分析、设计、实现、测试、部署和维护等阶段。
# 软件质量属性是衡量软件系统质量的重要指标，包括可靠性、安全性、性能、可维护性等。
# 软件复杂度管理是软件工程的核心挑战之一，高复杂度会增加开发和维护成本。
# 技术债务是软件开发过程中为了快速交付而采取的短期解决方案，需要及时识别和管理。
# 可维护性、可扩展性和可测试性是软件系统的重要特性，良好的设计可以提高这些特性。

# 延伸学习建议
# 1. 学习敏捷开发方法，如Scrum、Kanban等
# 2. 学习软件架构设计原则和模式
# 3. 学习DevOps实践，如持续集成、持续交付等
# 4. 学习软件测试方法和工具
# 5. 学习代码质量评估工具和方法
# 6. 参与开源项目，实践软件工程原则
# 7. 学习项目管理知识，如PMP、敏捷项目管理等