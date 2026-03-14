"""
文件名: 07_tree_basics.py
主题: 树的基础

学习目标:
1. 理解树的基本概念和特性
2. 掌握二叉树的基本操作
3. 理解二叉搜索树的特性和应用
4. 掌握树的遍历方法
5. 理解树在系统设计中的应用

核心概念详解:
- 树：一种非线性数据结构，由节点和边组成，没有环
- 根节点：树的起始节点
- 父节点：有子节点的节点
- 子节点：被父节点指向的节点
- 叶子节点：没有子节点的节点
- 深度：从根节点到当前节点的路径长度
- 高度：从当前节点到最远叶子节点的路径长度

相关概念:
- 二叉树：每个节点最多有两个子节点的树
- 二叉搜索树：左子树的所有节点值小于根节点，右子树的所有节点值大于根节点
- 平衡树：左右子树高度差不超过1的树
- 完全二叉树：除了最后一层，其他层的节点都被填满，且最后一层的节点从左到右依次排列
- 满二叉树：所有叶子节点都在同一层，且每个非叶子节点都有两个子节点

复杂度分析:
- 二叉树遍历：O(n)
- 二叉搜索树查找：平均O(log n)，最坏O(n)
- 二叉搜索树插入：平均O(log n)，最坏O(n)
- 二叉搜索树删除：平均O(log n)，最坏O(n)

工程意义:
- 树在文件系统、数据库索引、编译器等场景中广泛应用
- 二叉搜索树是许多高级数据结构的基础
- 树在系统的层次结构表示中起着重要作用

架构关联:
- 树在数据库的索引结构中用于快速查找
- 树在文件系统中用于组织文件和目录
- 架构师需要理解树的工作原理以设计高效的层次结构

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中，需要考虑树的平衡和性能优化
"""

# 树的基础

## 什么是树？

树是一种非线性数据结构，它由节点和边组成，具有以下特性：

1. **层次性**：树具有明显的层次结构
2. **无环性**：树中不存在环
3. **根节点**：有且仅有一个根节点
4. **父子关系**：除根节点外，每个节点有且仅有一个父节点
5. **子树**：每个节点及其后代构成一棵子树

## 二叉树

二叉树是一种特殊的树，每个节点最多有两个子节点，分别称为左子节点和右子节点。

### 二叉树的实现

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        """
        二叉树节点
        val: 节点值
        left: 左子节点
        right: 右子节点
        """
        self.val = val
        self.left = left
        self.right = right

class BinaryTree:
    def __init__(self, root=None):
        """
        初始化二叉树
        root: 根节点
        """
        self.root = root
    
    def preorder_traversal(self, node):
        """
        前序遍历：根 -> 左 -> 右
        时间复杂度：O(n)
        """
        result = []
        if node:
            result.append(node.val)
            result.extend(self.preorder_traversal(node.left))
            result.extend(self.preorder_traversal(node.right))
        return result
    
    def inorder_traversal(self, node):
        """
        中序遍历：左 -> 根 -> 右
        时间复杂度：O(n)
        """
        result = []
        if node:
            result.extend(self.inorder_traversal(node.left))
            result.append(node.val)
            result.extend(self.inorder_traversal(node.right))
        return result
    
    def postorder_traversal(self, node):
        """
        后序遍历：左 -> 右 -> 根
        时间复杂度：O(n)
        """
        result = []
        if node:
            result.extend(self.postorder_traversal(node.left))
            result.extend(self.postorder_traversal(node.right))
            result.append(node.val)
        return result
    
    def level_order_traversal(self):
        """
        层序遍历：按层次从上到下，从左到右
        时间复杂度：O(n)
        """
        if not self.root:
            return []
        
        result = []
        queue = [self.root]
        
        while queue:
            level_size = len(queue)
            level = []
            for _ in range(level_size):
                node = queue.pop(0)
                level.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            result.append(level)
        
        return result
    
    def height(self, node):
        """
        计算树的高度
        时间复杂度：O(n)
        """
        if not node:
            return 0
        return 1 + max(self.height(node.left), self.height(node.right))
    
    def size(self, node):
        """
        计算树的节点数
        时间复杂度：O(n)
        """
        if not node:
            return 0
        return 1 + self.size(node.left) + self.size(node.right)
```

## 二叉搜索树

二叉搜索树（BST）是一种特殊的二叉树，它具有以下特性：

1. **左子树**：左子树的所有节点值都小于根节点的值
2. **右子树**：右子树的所有节点值都大于根节点的值
3. **递归性质**：左右子树也都是二叉搜索树

### 二叉搜索树的实现

```python
class BinarySearchTree:
    def __init__(self):
        """
        初始化二叉搜索树
        """
        self.root = None
    
    def insert(self, val):
        """
        插入节点
        时间复杂度：平均O(log n)，最坏O(n)
        """
        self.root = self._insert_recursive(self.root, val)
    
    def _insert_recursive(self, node, val):
        """
        递归插入节点
        """
        if not node:
            return TreeNode(val)
        if val < node.val:
            node.left = self._insert_recursive(node.left, val)
        elif val > node.val:
            node.right = self._insert_recursive(node.right, val)
        # 相等的值不插入（可以根据需要修改）
        return node
    
    def search(self, val):
        """
        搜索节点
        时间复杂度：平均O(log n)，最坏O(n)
        """
        return self._search_recursive(self.root, val)
    
    def _search_recursive(self, node, val):
        """
        递归搜索节点
        """
        if not node:
            return False
        if val == node.val:
            return True
        elif val < node.val:
            return self._search_recursive(node.left, val)
        else:
            return self._search_recursive(node.right, val)
    
    def delete(self, val):
        """
        删除节点
        时间复杂度：平均O(log n)，最坏O(n)
        """
        self.root = self._delete_recursive(self.root, val)
    
    def _delete_recursive(self, node, val):
        """
        递归删除节点
        """
        if not node:
            return node
        
        # 查找要删除的节点
        if val < node.val:
            node.left = self._delete_recursive(node.left, val)
        elif val > node.val:
            node.right = self._delete_recursive(node.right, val)
        else:
            # 找到要删除的节点
            # 情况1：叶子节点
            if not node.left and not node.right:
                return None
            # 情况2：只有一个子节点
            elif not node.left:
                return node.right
            elif not node.right:
                return node.left
            # 情况3：有两个子节点
            else:
                # 找到右子树的最小值
                min_node = self._find_min(node.right)
                # 用最小值替换当前节点
                node.val = min_node.val
                # 删除右子树中的最小值节点
                node.right = self._delete_recursive(node.right, min_node.val)
        
        return node
    
    def _find_min(self, node):
        """
        找到树中的最小值节点
        """
        current = node
        while current.left:
            current = current.left
        return current
    
    def inorder_traversal(self):
        """
        中序遍历（二叉搜索树的中序遍历结果是有序的）
        """
        result = []
        self._inorder_recursive(self.root, result)
        return result
    
    def _inorder_recursive(self, node, result):
        """
        递归中序遍历
        """
        if node:
            self._inorder_recursive(node.left, result)
            result.append(node.val)
            self._inorder_recursive(node.right, result)
```

## 树的工程应用

### 应用场景

1. **文件系统**：使用树结构组织文件和目录
2. **数据库索引**：如B树、B+树等
3. **编译器**：语法树的构建和遍历
4. **决策树**：机器学习中的分类算法
5. **组织结构**：公司的组织架构
6. **路由表**：网络路由中的路由表

### 实际应用示例

#### 示例1：二叉搜索树的应用

```python
def find_kth_smallest(root, k):
    """
    找出二叉搜索树中第k小的元素
    
    时间复杂度：O(h + k)，其中h是树的高度
    """
    stack = []
    current = root
    count = 0
    
    while current or stack:
        while current:
            stack.append(current)
            current = current.left
        current = stack.pop()
        count += 1
        if count == k:
            return current.val
        current = current.right
    
    return None
```

#### 示例2：树的深度计算

```python
def max_depth(root):
    """
    计算二叉树的最大深度
    
    时间复杂度：O(n)
    """
    if not root:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))
```

#### 示例3：平衡二叉树检查

```python
def is_balanced(root):
    """
    检查二叉树是否平衡
    
    时间复杂度：O(n)
    """
    def check_height(node):
        if not node:
            return 0
        left_height = check_height(node.left)
        if left_height == -1:
            return -1
        right_height = check_height(node.right)
        if right_height == -1:
            return -1
        if abs(left_height - right_height) > 1:
            return -1
        return 1 + max(left_height, right_height)
    
    return check_height(root) != -1
```

## 树与其他数据结构的对比

| 数据结构 | 查找时间 | 插入时间 | 删除时间 | 适用场景 |
|---------|---------|---------|---------|----------|
| 二叉搜索树 | O(log n) | O(log n) | O(log n) | 有序数据的查找、插入、删除 |
| 数组 | O(1)（随机访问） | O(n) | O(n) | 随机访问、静态数据 |
| 链表 | O(n) | O(1) | O(1) | 频繁插入删除 |
| 哈希表 | O(1) | O(1) | O(1) | 快速查找、插入、删除 |

## 常见错误与误区

1. **树的遍历顺序错误**：混淆前序、中序、后序遍历的顺序
2. **二叉搜索树的性质理解错误**：错误实现二叉搜索树的插入和删除操作
3. **树的平衡问题**：忽略树的平衡性，导致树退化为链表
4. **内存泄漏**：在删除节点时没有正确释放内存
5. **递归深度过大**：在处理深层树时可能导致栈溢出

## 架构师视角

作为架构师，你需要：

1. **选择合适的树结构**：根据具体场景选择二叉树、二叉搜索树或其他树结构
2. **考虑树的平衡**：在需要保证O(log n)时间复杂度的场景中，使用平衡树
3. **优化树的操作**：根据具体需求优化树的插入、删除和查找操作
4. **理解树在系统中的应用**：如在数据库索引、文件系统等中的使用
5. **设计基于树的系统**：如文件系统、组织架构系统等

## 面试可能的问题

1. 解释树的基本概念和特性
2. 二叉树和二叉搜索树的区别
3. 树的遍历方法有哪些？
4. 如何实现二叉搜索树的插入和删除操作？
5. 树在系统设计中的应用场景
6. 如何检查二叉树是否平衡？

## 延伸学习建议

1. 学习平衡树的实现，如AVL树、红黑树
2. 研究B树和B+树在数据库中的应用
3. 学习树的序列化和反序列化
4. 了解树在分布式系统中的应用
5. 实践实现各种树结构和算法

# 示例运行

if __name__ == "__main__":
    # 测试二叉树
    print("测试二叉树:")
    # 构建一个二叉树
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
    
    tree = BinaryTree(root)
    print(f"前序遍历: {tree.preorder_traversal(root)}")
    print(f"中序遍历: {tree.inorder_traversal(root)}")
    print(f"后序遍历: {tree.postorder_traversal(root)}")
    print(f"层序遍历: {tree.level_order_traversal()}")
    print(f"树的高度: {tree.height(root)}")
    print(f"树的节点数: {tree.size(root)}")
    
    # 测试二叉搜索树
    print("\n测试二叉搜索树:")
    bst = BinarySearchTree()
    values = [5, 3, 7, 2, 4, 6, 8]
    for val in values:
        bst.insert(val)
    print(f"中序遍历（有序）: {bst.inorder_traversal()}")
    print(f"搜索3: {bst.search(3)}")
    print(f"搜索9: {bst.search(9)}")
    
    # 删除节点
    bst.delete(3)
    print(f"删除3后中序遍历: {bst.inorder_traversal()}")
    
    # 测试第k小元素
    print(f"第3小元素: {find_kth_smallest(bst.root, 3)}")
    
    # 测试最大深度
    print(f"二叉树最大深度: {max_depth(root)}")
    
    # 测试平衡树检查
    print(f"二叉树是否平衡: {is_balanced(root)}")
    
    # 创建一个不平衡的树
    unbalanced_root = TreeNode(1)
    unbalanced_root.left = TreeNode(2)
    unbalanced_root.left.left = TreeNode(3)
    unbalanced_root.left.left.left = TreeNode(4)
    print(f"不平衡树是否平衡: {is_balanced(unbalanced_root)}")