"""
文件名: 03_stack.py
主题: 栈

学习目标:
1. 理解栈的基本概念和特性
2. 掌握栈的基本操作
3. 理解栈在系统设计中的应用
4. 掌握栈的实现方法

核心概念详解:
- 栈：一种后进先出(LIFO)的线性数据结构
- 入栈：将元素添加到栈顶
- 出栈：从栈顶移除元素
- 栈顶：栈中最新添加的元素
- 栈底：栈中最早添加的元素

相关概念:
- 栈的容量：栈可以存储的元素数量
- 栈的长度：栈当前存储的元素数量
- 栈溢出：栈的容量达到上限，无法再添加元素
- 栈下溢：栈为空时尝试出栈操作

复杂度分析:
- 入栈：O(1)
- 出栈：O(1)
- 查看栈顶：O(1)
- 搜索：O(n)

工程意义:
- 栈在函数调用、表达式求值、括号匹配等场景中广泛应用
- 栈是许多算法和数据结构的基础，如深度优先搜索
- 栈在编译器和解释器的实现中起着重要作用

架构关联:
- 栈在操作系统的进程管理中用于存储函数调用栈
- 栈在内存管理中用于动态内存分配
- 架构师需要理解栈的工作原理以优化系统性能

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中，Python的list可以作为栈使用
"""

# 栈

## 什么是栈？

栈是一种线性数据结构，它遵循后进先出（Last-In-First-Out, LIFO）的原则。栈的特点是：

1. **后进先出**：最后添加的元素最先被移除
2. **操作受限**：只能在栈顶进行插入和删除操作
3. **线性结构**：元素之间存在线性关系

## 栈的基本操作

### 入栈（Push）

将元素添加到栈顶，时间复杂度为O(1)。

### 出栈（Pop）

从栈顶移除元素并返回，时间复杂度为O(1)。

### 查看栈顶（Peek）

返回栈顶元素但不移除，时间复杂度为O(1)。

### 判空（Is Empty）

检查栈是否为空，时间复杂度为O(1)。

### 获取大小（Size）

返回栈中元素的数量，时间复杂度为O(1)。

## 栈的实现

### 使用数组实现

```python
class Stack:
    def __init__(self, capacity=None):
        """
        初始化栈
        capacity: 栈的容量，None表示无限制
        """
        self.stack = []
        self.capacity = capacity
    
    def push(self, item):
        """
        入栈操作
        时间复杂度：O(1)
        """
        if self.capacity is not None and len(self.stack) >= self.capacity:
            raise Exception("Stack overflow")
        self.stack.append(item)
    
    def pop(self):
        """
        出栈操作
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Stack underflow")
        return self.stack.pop()
    
    def peek(self):
        """
        查看栈顶元素
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Stack is empty")
        return self.stack[-1]
    
    def is_empty(self):
        """
        检查栈是否为空
        时间复杂度：O(1)
        """
        return len(self.stack) == 0
    
    def size(self):
        """
        返回栈的大小
        时间复杂度：O(1)
        """
        return len(self.stack)
    
    def __str__(self):
        """
        返回栈的字符串表示
        """
        return str(self.stack)
```

### 使用链表实现

```python
class Node:
    def __init__(self, val=0, next=None):
        """
        链表节点
        """
        self.val = val
        self.next = next

class LinkedStack:
    def __init__(self):
        """
        初始化链表栈
        """
        self.top = None
        self.size = 0
    
    def push(self, item):
        """
        入栈操作
        时间复杂度：O(1)
        """
        new_node = Node(item)
        new_node.next = self.top
        self.top = new_node
        self.size += 1
    
    def pop(self):
        """
        出栈操作
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Stack underflow")
        value = self.top.val
        self.top = self.top.next
        self.size -= 1
        return value
    
    def peek(self):
        """
        查看栈顶元素
        时间复杂度：O(1)
        """
        if self.is_empty():
            raise Exception("Stack is empty")
        return self.top.val
    
    def is_empty(self):
        """
        检查栈是否为空
        时间复杂度：O(1)
        """
        return self.top is None
    
    def size(self):
        """
        返回栈的大小
        时间复杂度：O(1)
        """
        return self.size
    
    def __str__(self):
        """
        返回栈的字符串表示
        """
        result = []
        current = self.top
        while current:
            result.append(str(current.val))
            current = current.next
        return "->".join(reversed(result)) if result else "Empty"
```

## 栈的工程应用

### 应用场景

1. **函数调用栈**：存储函数调用的上下文信息
2. **表达式求值**：计算算术表达式的值
3. **括号匹配**：检查表达式中的括号是否匹配
4. **深度优先搜索**：遍历图或树的算法
5. **撤销操作**：实现编辑器的撤销功能
6. **浏览器历史记录**：前进/后退功能的实现

### 实际应用示例

#### 示例1：括号匹配

```python
def is_valid_parentheses(s):
    """
    检查字符串中的括号是否匹配
    时间复杂度：O(n)
    空间复杂度：O(n)
    """
    stack = []
    mapping = {")": "(", "}": "{", "]": "["}
    
    for char in s:
        if char in mapping:
            # 如果是右括号，检查栈顶是否匹配
            top_element = stack.pop() if stack else '#'
            if mapping[char] != top_element:
                return False
        else:
            # 如果是左括号，入栈
            stack.append(char)
    
    return not stack
```

#### 示例2：表达式求值

```python
def evaluate_expression(expression):
    """
    计算后缀表达式的值
    时间复杂度：O(n)
    空间复杂度：O(n)
    """
    stack = []
    operators = {'+', '-', '*', '/'}
    
    for token in expression.split():
        if token not in operators:
            # 操作数入栈
            stack.append(float(token))
        else:
            # 操作符，弹出两个操作数进行计算
            b = stack.pop()
            a = stack.pop()
            if token == '+':
                stack.append(a + b)
            elif token == '-':
                stack.append(a - b)
            elif token == '*':
                stack.append(a * b)
            elif token == '/':
                stack.append(a / b)
    
    return stack[0] if stack else 0
```

#### 示例3：深度优先搜索

```python
def dfs(graph, start):
    """
    使用栈实现深度优先搜索
    时间复杂度：O(V + E)
    空间复杂度：O(V)
    """
    visited = set()
    stack = [start]
    result = []
    
    while stack:
        node = stack.pop()
        if node not in visited:
            visited.add(node)
            result.append(node)
            # 将邻接节点入栈，注意顺序，保证遍历顺序正确
            for neighbor in reversed(graph.get(node, [])):
                if neighbor not in visited:
                    stack.append(neighbor)
    
    return result
```

## 栈与其他数据结构的对比

| 数据结构 | 操作特点 | 应用场景 |
|---------|---------|----------|
| 栈 | 后进先出 | 函数调用、表达式求值、括号匹配 |
| 队列 | 先进先出 | 任务调度、消息队列、广度优先搜索 |
| 数组 | 随机访问 | 需要快速访问元素的场景 |
| 链表 | 灵活插入删除 | 需要频繁插入删除的场景 |

## 常见错误与误区

1. **栈溢出**：在固定容量的栈中添加过多元素
2. **栈下溢**：在空栈上执行出栈操作
3. **内存泄漏**：在使用链表实现栈时，删除节点后没有释放内存
4. **错误的操作顺序**：在需要后进先出的场景中使用了先进先出的数据结构
5. **栈的滥用**：在不适合的场景中使用栈

## 架构师视角

作为架构师，你需要：

1. **选择合适的栈实现**：根据具体场景选择数组或链表实现
2. **考虑栈的容量**：在资源受限的环境中，合理设置栈的容量
3. **优化栈的使用**：避免栈溢出和栈下溢的情况
4. **理解栈在系统中的应用**：如函数调用栈、表达式求值等
5. **设计基于栈的算法**：如深度优先搜索、表达式解析等

## 面试可能的问题

1. 解释栈的特性和优缺点
2. 栈的实现方法有哪些？
3. 如何使用栈实现括号匹配？
4. 栈在函数调用中的作用是什么？
5. 栈在系统设计中的应用场景

## 延伸学习建议

1. 学习栈在编译器中的应用
2. 研究栈在内存管理中的作用
3. 学习基于栈的算法，如回溯法
4. 了解栈在多线程环境中的使用
5. 实践实现栈的各种变体，如双栈、最小栈等

# 示例运行

if __name__ == "__main__":
    # 测试数组实现的栈
    print("测试数组实现的栈:")
    stack = Stack()
    stack.push(1)
    stack.push(2)
    stack.push(3)
    print(f"入栈后: {stack}")
    print(f"栈顶元素: {stack.peek()}")
    print(f"出栈元素: {stack.pop()}")
    print(f"出栈后: {stack}")
    print(f"栈是否为空: {stack.is_empty()}")
    print(f"栈的大小: {stack.size()}")
    
    # 测试链表实现的栈
    print("\n测试链表实现的栈:")
    linked_stack = LinkedStack()
    linked_stack.push(1)
    linked_stack.push(2)
    linked_stack.push(3)
    print(f"入栈后: {linked_stack}")
    print(f"栈顶元素: {linked_stack.peek()}")
    print(f"出栈元素: {linked_stack.pop()}")
    print(f"出栈后: {linked_stack}")
    print(f"栈是否为空: {linked_stack.is_empty()}")
    print(f"栈的大小: {linked_stack.size()}")
    
    # 测试括号匹配
    print("\n测试括号匹配:")
    test_cases = ["()", "()[]{}", "(]", "([)]", "{[]}"]
    for test in test_cases:
        print(f"'{test}' -> {is_valid_parentheses(test)}")
    
    # 测试表达式求值
    print("\n测试表达式求值:")
    expression = "3 4 + 2 * 7 /"
    print(f"表达式: {expression}")
    print(f"结果: {evaluate_expression(expression)}")
    
    # 测试深度优先搜索
    print("\n测试深度优先搜索:")
    graph = {
        'A': ['B', 'C'],
        'B': ['D', 'E'],
        'C': ['F'],
        'D': [],
        'E': ['F'],
        'F': []
    }
    print(f"图: {graph}")
    print(f"DFS遍历结果: {dfs(graph, 'A')}")