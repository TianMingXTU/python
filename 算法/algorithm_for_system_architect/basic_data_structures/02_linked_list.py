"""
文件名: 02_linked_list.py
主题: 链表

学习目标:
1. 理解链表的基本概念和特性
2. 掌握单链表和双链表的实现
3. 理解链表在系统设计中的应用
4. 掌握链表的基本操作

核心概念详解:
- 链表：一种线性数据结构，通过指针连接节点
- 节点：链表中的基本单位，包含数据和指向下一个节点的指针
- 单链表：每个节点只有一个指向下一个节点的指针
- 双链表：每个节点有两个指针，分别指向前一个和后一个节点

相关概念:
- 头节点：链表的第一个节点
- 尾节点：链表的最后一个节点
- 循环链表：尾节点指向头节点的链表
- 双向循环链表：双链表的尾节点指向头节点，头节点的前驱指向尾节点

复杂度分析:
- 访问：O(n)
- 搜索：O(n)
- 插入：O(1)（已知插入位置）
- 删除：O(1)（已知删除位置）

工程意义:
- 链表在需要频繁插入和删除操作的场景下具有优势
- 链表的动态内存分配特性使其在内存管理上更加灵活
- 链表是许多高级数据结构的基础，如栈、队列、哈希表等

架构关联:
- 链表在操作系统的内存管理中广泛应用
- 链表在数据库的索引结构中也有应用
- 架构师需要根据具体场景选择链表或数组

注意:
- 这是教学实现，重点在于概念理解
- 实际工程中需要考虑内存管理、并发安全等因素
"""

# 链表

## 什么是链表？

链表是一种线性数据结构，它通过指针将一系列节点连接起来。链表的特点是：

1. **非连续内存**：节点在内存中可以是分散的
2. **动态大小**：可以根据需要动态添加或删除节点
3. **顺序访问**：只能通过指针从表头开始顺序访问
4. **灵活插入删除**：在已知位置插入或删除节点的时间复杂度为O(1)

## 单链表

### 单链表的实现

```python
class ListNode:
    def __init__(self, val=0, next=None):
        """
        单链表节点
        val: 节点值
        next: 指向下一个节点的指针
        """
        self.val = val
        self.next = next

class SinglyLinkedList:
    def __init__(self):
        """
        初始化单链表
        """
        self.head = None
        self.size = 0
    
    def get(self, index):
        """
        获取指定索引的节点值
        时间复杂度：O(n)
        """
        if index < 0 or index >= self.size:
            return -1
        current = self.head
        for _ in range(index):
            current = current.next
        return current.val
    
    def add_at_head(self, val):
        """
        在表头添加节点
        时间复杂度：O(1)
        """
        new_node = ListNode(val)
        new_node.next = self.head
        self.head = new_node
        self.size += 1
    
    def add_at_tail(self, val):
        """
        在表尾添加节点
        时间复杂度：O(n)
        """
        new_node = ListNode(val)
        if not self.head:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node
        self.size += 1
    
    def add_at_index(self, index, val):
        """
        在指定位置添加节点
        时间复杂度：O(n)
        """
        if index < 0 or index > self.size:
            return
        if index == 0:
            self.add_at_head(val)
            return
        new_node = ListNode(val)
        current = self.head
        for _ in range(index - 1):
            current = current.next
        new_node.next = current.next
        current.next = new_node
        self.size += 1
    
    def delete_at_index(self, index):
        """
        删除指定位置的节点
        时间复杂度：O(n)
        """
        if index < 0 or index >= self.size:
            return
        if index == 0:
            self.head = self.head.next
        else:
            current = self.head
            for _ in range(index - 1):
                current = current.next
            current.next = current.next.next
        self.size -= 1
    
    def __str__(self):
        """
        返回链表的字符串表示
        """
        result = []
        current = self.head
        while current:
            result.append(str(current.val))
            current = current.next
        return "->".join(result) if result else "Empty"
```

## 双链表

### 双链表的实现

```python
class DoublyListNode:
    def __init__(self, val=0, prev=None, next=None):
        """
        双链表节点
        val: 节点值
        prev: 指向前一个节点的指针
        next: 指向下一个节点的指针
        """
        self.val = val
        self.prev = prev
        self.next = next

class DoublyLinkedList:
    def __init__(self):
        """
        初始化双链表
        """
        # 使用哨兵节点简化操作
        self.head = DoublyListNode()
        self.tail = DoublyListNode()
        self.head.next = self.tail
        self.tail.prev = self.head
        self.size = 0
    
    def get(self, index):
        """
        获取指定索引的节点值
        时间复杂度：O(n)
        """
        if index < 0 or index >= self.size:
            return -1
        # 根据索引位置选择从头部或尾部遍历
        if index < self.size // 2:
            current = self.head.next
            for _ in range(index):
                current = current.next
        else:
            current = self.tail.prev
            for _ in range(self.size - 1 - index):
                current = current.prev
        return current.val
    
    def add_at_head(self, val):
        """
        在表头添加节点
        时间复杂度：O(1)
        """
        new_node = DoublyListNode(val)
        new_node.next = self.head.next
        new_node.prev = self.head
        self.head.next.prev = new_node
        self.head.next = new_node
        self.size += 1
    
    def add_at_tail(self, val):
        """
        在表尾添加节点
        时间复杂度：O(1)
        """
        new_node = DoublyListNode(val)
        new_node.prev = self.tail.prev
        new_node.next = self.tail
        self.tail.prev.next = new_node
        self.tail.prev = new_node
        self.size += 1
    
    def add_at_index(self, index, val):
        """
        在指定位置添加节点
        时间复杂度：O(n)
        """
        if index < 0 or index > self.size:
            return
        if index == 0:
            self.add_at_head(val)
            return
        if index == self.size:
            self.add_at_tail(val)
            return
        # 根据索引位置选择从头部或尾部遍历
        if index < self.size // 2:
            current = self.head.next
            for _ in range(index - 1):
                current = current.next
        else:
            current = self.tail.prev
            for _ in range(self.size - index):
                current = current.prev
        new_node = DoublyListNode(val)
        new_node.next = current.next
        new_node.prev = current
        current.next.prev = new_node
        current.next = new_node
        self.size += 1
    
    def delete_at_index(self, index):
        """
        删除指定位置的节点
        时间复杂度：O(n)
        """
        if index < 0 or index >= self.size:
            return
        # 根据索引位置选择从头部或尾部遍历
        if index < self.size // 2:
            current = self.head.next
            for _ in range(index):
                current = current.next
        else:
            current = self.tail.prev
            for _ in range(self.size - 1 - index):
                current = current.prev
        current.prev.next = current.next
        current.next.prev = current.prev
        self.size -= 1
    
    def __str__(self):
        """
        返回链表的字符串表示
        """
        result = []
        current = self.head.next
        while current != self.tail:
            result.append(str(current.val))
            current = current.next
        return "<->".join(result) if result else "Empty"
```

## 链表的工程应用

### 应用场景

1. **操作系统内存管理**：使用链表管理内存块
2. **浏览器历史记录**：使用双向链表实现前进/后退功能
3. **LRU缓存**：使用双向链表和哈希表实现
4. **多项式表示**：使用链表表示多项式
5. **图的邻接表表示**：使用链表存储图的边

### 实际应用示例

#### 示例1：反转链表

```python
def reverse_list(head):
    """
    反转单链表
    时间复杂度：O(n)
    空间复杂度：O(1)
    """
    prev = None
    current = head
    while current:
        next_temp = current.next
        current.next = prev
        prev = current
        current = next_temp
    return prev
```

#### 示例2：检测链表中的环

```python
def has_cycle(head):
    """
    检测链表中是否有环
    时间复杂度：O(n)
    空间复杂度：O(1)
    """
    if not head or not head.next:
        return False
    slow = head
    fast = head.next
    while slow != fast:
        if not fast or not fast.next:
            return False
        slow = slow.next
        fast = fast.next.next
    return True
```

## 链表与数组的对比

| 操作 | 数组 | 链表 |
|------|------|------|
| 访问元素 | O(1) | O(n) |
| 插入/删除（头部） | O(n) | O(1) |
| 插入/删除（中间） | O(n) | O(1)（已知位置） |
| 插入/删除（尾部） | O(1)（动态数组） | O(1)（双链表） |
| 内存布局 | 连续 | 分散 |
| 内存利用 | 固定大小，可能浪费 | 动态分配，利用率高 |
| 缓存友好性 | 好 | 差 |

## 常见错误与误区

1. **空指针异常**：访问空链表的节点
2. **指针操作错误**：在插入或删除节点时，指针指向错误
3. **内存泄漏**：在某些语言中，删除节点后没有释放内存
4. **边界条件处理不当**：如链表为空、只有一个节点等情况
5. **循环链表检测**：在遍历链表时没有检测是否有环

## 架构师视角

作为架构师，你需要：

1. **选择合适的数据结构**：根据具体场景选择链表或数组
2. **考虑性能权衡**：在访问速度和插入/删除效率之间做出权衡
3. **设计合理的链表结构**：根据需要选择单链表、双链表或循环链表
4. **优化链表操作**：如使用哨兵节点简化边界条件处理
5. **理解链表在系统中的应用**：如在内存管理、缓存等系统组件中的使用

## 面试可能的问题

1. 解释链表的特性和优缺点
2. 单链表和双链表的区别
3. 如何检测链表中的环
4. 如何反转链表
5. 链表在系统设计中的应用场景

## 延伸学习建议

1. 学习循环链表的实现和应用
2. 研究链表在不同编程语言中的实现差异
3. 学习链表的高级操作，如合并、排序等
4. 了解链表在并发环境中的使用
5. 实践实现基于链表的高级数据结构

# 示例运行

if __name__ == "__main__":
    # 测试单链表
    print("测试单链表:")
    sll = SinglyLinkedList()
    sll.add_at_head(1)
    sll.add_at_tail(3)
    sll.add_at_index(1, 2)
    print(f"添加元素后: {sll}")
    print(f"获取索引1的元素: {sll.get(1)}")
    sll.delete_at_index(1)
    print(f"删除索引1的元素后: {sll}")
    
    # 测试双链表
    print("\n测试双链表:")
    dll = DoublyLinkedList()
    dll.add_at_head(1)
    dll.add_at_tail(3)
    dll.add_at_index(1, 2)
    print(f"添加元素后: {dll}")
    print(f"获取索引1的元素: {dll.get(1)}")
    dll.delete_at_index(1)
    print(f"删除索引1的元素后: {dll}")
    
    # 测试反转链表
    print("\n测试反转链表:")
    # 构建链表: 1->2->3->4->5
    head = ListNode(1)
    current = head
    for i in range(2, 6):
        current.next = ListNode(i)
        current = current.next
    print("原链表:")
    current = head
    while current:
        print(current.val, end="->")
        current = current.next
    print("None")
    
    reversed_head = reverse_list(head)
    print("反转后:")
    current = reversed_head
    while current:
        print(current.val, end="->")
        current = current.next
    print("None")
    
    # 测试检测环
    print("\n测试检测环:")
    # 构建有环的链表
    head = ListNode(1)
    current = head
    for i in range(2, 5):
        current.next = ListNode(i)
        current = current.next
    # 创建环：4->2
    current.next = head.next
    print(f"有环链表: {has_cycle(head)}")
    
    # 构建无环的链表
    head = ListNode(1)
    current = head
    for i in range(2, 5):
        current.next = ListNode(i)
        current = current.next
    print(f"无环链表: {has_cycle(head)}")