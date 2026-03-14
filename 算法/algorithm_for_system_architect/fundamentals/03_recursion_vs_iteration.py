"""
文件名: 03_recursion_vs_iteration.py
主题: 递归与迭代的工程应用

学习目标:
1. 理解递归和迭代的基本概念
2. 掌握递归和迭代的实现方法
3. 理解递归和迭代的优缺点
4. 学会在工程中选择合适的方法

核心概念详解:
- 递归：函数直接或间接调用自身的过程
- 迭代：通过循环重复执行操作的过程
- 递归深度：递归调用的层级数
- 栈溢出：递归深度过大导致的栈空间不足

相关概念:
- 尾递归：递归调用是函数的最后一个操作
- 记忆化：存储中间计算结果以避免重复计算
- 分治：将问题分解为子问题并递归解决

复杂度分析:
- 时间复杂度：递归和迭代在时间复杂度上可能相同，但常数因子可能不同
- 空间复杂度：递归通常需要额外的栈空间，而迭代通常使用常数空间

工程意义:
- 递归代码简洁易读，适合解决具有递归结构的问题
- 迭代代码效率更高，适合性能敏感的场景
- 选择合适的方法对系统性能和可维护性有重要影响

架构关联:
- 递归在解析器、编译器、树结构处理等场景中广泛应用
- 迭代在实时系统、嵌入式系统等对性能要求高的场景中更受欢迎
- 架构师需要根据具体场景选择合适的实现方式

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中需要考虑栈空间限制、性能要求等因素
"""

# 递归与迭代的工程应用

## 什么是递归？

递归是指函数直接或间接调用自身的过程。递归通常具有以下特点：

1. **基本情况**：递归终止的条件
2. **递归情况**：将问题分解为更小的子问题
3. **自相似性**：问题和子问题具有相同的结构

### 递归的优点

- **代码简洁**：递归代码通常更简洁、易读
- **问题分解**：将复杂问题分解为更小的子问题
- **自然表达**：某些问题（如树、图遍历）用递归表达更自然

### 递归的缺点

- **栈溢出**：递归深度过大可能导致栈溢出
- **性能开销**：每次递归调用都需要保存上下文，有额外开销
- **重复计算**：可能导致重复计算，影响性能

## 什么是迭代？

迭代是通过循环重复执行操作的过程。迭代通常使用for或while循环实现。

### 迭代的优点

- **内存效率**：不需要额外的栈空间
- **性能高效**：避免了函数调用的开销
- **可控性强**：更容易控制执行流程

### 迭代的缺点

- **代码复杂度**：某些问题用迭代实现可能更复杂
- **可读性**：对于具有递归结构的问题，迭代代码可能更难理解

## 递归与迭代的转换

许多递归算法可以转换为迭代算法，反之亦然。转换的关键是理解问题的本质结构。

### 示例1：计算阶乘

#### 递归实现

```python
def factorial_recursive(n):
    """
    递归计算阶乘
    时间复杂度：O(n)
    空间复杂度：O(n) - 递归调用栈
    """
    if n <= 1:
        return 1
    return n * factorial_recursive(n-1)
```

#### 迭代实现

```python
def factorial_iterative(n):
    """
    迭代计算阶乘
    时间复杂度：O(n)
    空间复杂度：O(1)
    """
    result = 1
    for i in range(1, n+1):
        result *= i
    return result
```

### 示例2：斐波那契数列

#### 递归实现

```python
def fibonacci_recursive(n):
    """
    递归计算斐波那契数列
    时间复杂度：O(2^n) - 有大量重复计算
    空间复杂度：O(n) - 递归调用栈
    """
    if n <= 1:
        return n
    return fibonacci_recursive(n-1) + fibonacci_recursive(n-2)
```

#### 迭代实现

```python
def fibonacci_iterative(n):
    """
    迭代计算斐波那契数列
    时间复杂度：O(n)
    空间复杂度：O(1)
    """
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n+1):
        a, b = b, a + b
    return b
```

### 示例3：二叉树遍历

#### 递归实现

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def preorder_traversal_recursive(root):
    """
    递归前序遍历二叉树
    时间复杂度：O(n)
    空间复杂度：O(h) - h为树的高度
    """
    result = []
    def traverse(node):
        if not node:
            return
        result.append(node.val)  # 访问根节点
        traverse(node.left)      # 遍历左子树
        traverse(node.right)     # 遍历右子树
    traverse(root)
    return result
```

#### 迭代实现

```python
def preorder_traversal_iterative(root):
    """
    迭代前序遍历二叉树
    时间复杂度：O(n)
    空间复杂度：O(h) - 需要栈来模拟递归
    """
    if not root:
        return []
    result = []
    stack = [root]
    while stack:
        node = stack.pop()
        result.append(node.val)  # 访问根节点
        # 先压入右子树，再压入左子树，这样弹出时先处理左子树
        if node.right:
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    return result
```

## 尾递归优化

尾递归是指递归调用是函数的最后一个操作。尾递归可以被编译器优化，避免栈溢出。

### 尾递归示例：计算阶乘

```python
def factorial_tail_recursive(n, accumulator=1):
    """
    尾递归计算阶乘
    时间复杂度：O(n)
    空间复杂度：O(1) - 如果编译器支持尾递归优化
    """
    if n <= 1:
        return accumulator
    return factorial_tail_recursive(n-1, n * accumulator)
```

**注意**：Python默认不支持尾递归优化，所以即使是尾递归，仍然可能导致栈溢出。

## 记忆化技术

记忆化是一种优化技术，通过存储中间计算结果来避免重复计算，常用于优化递归算法。

### 记忆化示例：斐波那契数列

```python
from functools import lru_cache

@lru_cache(maxsize=None)
def fibonacci_memoized(n):
    """
    记忆化计算斐波那契数列
    时间复杂度：O(n)
    空间复杂度：O(n) - 存储中间结果
    """
    if n <= 1:
        return n
    return fibonacci_memoized(n-1) + fibonacci_memoized(n-2)
```

## 工程应用场景

### 适合使用递归的场景

1. **树结构处理**：如遍历、搜索、构建等
2. **图算法**：如深度优先搜索
3. **分治算法**：如快速排序、归并排序
4. **解析器**：如语法分析
5. **回溯算法**：如八皇后问题、迷宫求解

### 适合使用迭代的场景

1. **性能敏感场景**：如实时系统、嵌入式系统
2. **大数据处理**：如大规模数据遍历
3. **栈空间受限场景**：如递归深度可能很大的情况
4. **简单循环操作**：如数组遍历、求和等

## 常见错误与误区

1. **无限递归**：忘记设置基本情况，导致无限递归
2. **栈溢出**：递归深度过大，导致栈空间不足
3. **重复计算**：没有使用记忆化技术，导致性能问题
4. **过度使用递归**：在不适合的场景使用递归，影响性能
5. **递归转换错误**：在将递归转换为迭代时逻辑错误

## 架构师视角

作为架构师，你需要：

1. **根据场景选择合适的方法**：在代码可读性和性能之间做出权衡
2. **考虑系统约束**：如内存限制、性能要求等
3. **优化递归算法**：使用记忆化、尾递归等技术优化递归性能
4. **评估递归深度**：确保递归深度不会导致栈溢出
5. **进行性能测试**：在实际场景中测试递归和迭代的性能差异

## 面试可能的问题

1. 解释递归和迭代的区别
2. 什么情况下应该使用递归，什么情况下应该使用迭代
3. 如何将递归算法转换为迭代算法
4. 什么是尾递归，为什么它很重要
5. 如何优化递归算法的性能

## 延伸学习建议

1. 学习分治算法的递归实现
2. 研究回溯算法的应用
3. 学习动态规划中的递归与迭代实现
4. 了解不同编程语言对尾递归的支持
5. 实践将复杂递归算法转换为迭代算法

# 示例运行

# 定义示例中使用的函数
def factorial_recursive(n):
    if n <= 1:
        return 1
    return n * factorial_recursive(n-1)

def factorial_iterative(n):
    result = 1
    for i in range(1, n+1):
        result *= i
    return result

def factorial_tail_recursive(n, accumulator=1):
    if n <= 1:
        return accumulator
    return factorial_tail_recursive(n-1, n * accumulator)

def fibonacci_recursive(n):
    if n <= 1:
        return n
    return fibonacci_recursive(n-1) + fibonacci_recursive(n-2)

def fibonacci_iterative(n):
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n+1):
        a, b = b, a + b
    return b

from functools import lru_cache

@lru_cache(maxsize=None)
def fibonacci_memoized(n):
    if n <= 1:
        return n
    return fibonacci_memoized(n-1) + fibonacci_memoized(n-2)

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def preorder_traversal_recursive(root):
    result = []
    def traverse(node):
        if not node:
            return
        result.append(node.val)
        traverse(node.left)
        traverse(node.right)
    traverse(root)
    return result

def preorder_traversal_iterative(root):
    if not root:
        return []
    result = []
    stack = [root]
    while stack:
        node = stack.pop()
        result.append(node.val)
        if node.right:
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    return result

if __name__ == "__main__":
    import time
    
    # 测试阶乘计算
    print("阶乘计算测试:")
    n = 20
    start = time.time()
    result_recursive = factorial_recursive(n)
    end = time.time()
    print(f"递归实现 - {n}! = {result_recursive}, 耗时: {end - start:.6f}秒")
    
    start = time.time()
    result_iterative = factorial_iterative(n)
    end = time.time()
    print(f"迭代实现 - {n}! = {result_iterative}, 耗时: {end - start:.6f}秒")
    
    start = time.time()
    result_tail = factorial_tail_recursive(n)
    end = time.time()
    print(f"尾递归实现 - {n}! = {result_tail}, 耗时: {end - start:.6f}秒")
    
    # 测试斐波那契数列
    print("\n斐波那契数列测试:")
    n = 30
    start = time.time()
    result_recursive = fibonacci_recursive(n)
    end = time.time()
    print(f"递归实现 - 第{n}项: {result_recursive}, 耗时: {end - start:.6f}秒")
    
    start = time.time()
    result_iterative = fibonacci_iterative(n)
    end = time.time()
    print(f"迭代实现 - 第{n}项: {result_iterative}, 耗时: {end - start:.6f}秒")
    
    start = time.time()
    result_memoized = fibonacci_memoized(n)
    end = time.time()
    print(f"记忆化实现 - 第{n}项: {result_memoized}, 耗时: {end - start:.6f}秒")
    
    # 测试二叉树遍历
    print("\n二叉树遍历测试:")
    # 构建一个简单的二叉树
    #       1
    #      / \
    #     2   3
    #    / \
    #   4   5
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.right = TreeNode(3)
    root.left.left = TreeNode(4)
    root.left.right = TreeNode(5)
    
    result_recursive = preorder_traversal_recursive(root)
    print(f"递归前序遍历: {result_recursive}")
    
    result_iterative = preorder_traversal_iterative(root)
    print(f"迭代前序遍历: {result_iterative}")