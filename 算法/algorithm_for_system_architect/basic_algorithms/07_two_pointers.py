"""
文件名: 07_two_pointers.py
主题: 双指针技巧 (Two Pointers Technique)

学习目标:
1. 理解双指针技巧的基本原理和思想
2. 掌握经典双指针问题的实现
3. 理解双指针技巧在系统设计中的应用

核心概念详解:
- 双指针技巧: 使用两个指针在数据结构（如数组、链表）上移动，以解决特定问题的方法
- 快慢指针: 一个指针移动速度快，一个指针移动速度慢，用于检测循环、寻找中间节点等
- 左右指针: 一个指针从左向右移动，一个指针从右向左移动，用于有序数组的查找、反转等
- 滑动窗口: 双指针的一种变体，用于解决子数组或子字符串问题

相关概念:
- 数组: 双指针最常用的数据结构
- 链表: 快慢指针在链表中的应用
- 滑动窗口: 双指针的扩展应用
- 时间复杂度优化: 双指针通常用于将时间复杂度从 O(n²) 优化到 O(n)

复杂度分析:
- 时间复杂度: 通常为 O(n)，其中 n 是数据结构的长度
- 空间复杂度: 通常为 O(1)，不需要额外的存储空间
- 最坏情况: 与时间复杂度相同

工程意义:
- 在数组处理中应用（如有序数组的查找、去重）
- 在链表处理中应用（如检测环、寻找中间节点）
- 在字符串处理中应用（如回文判断、反转）
- 在排序算法中应用（如归并排序的合并步骤）

架构关联:
- 影响系统的处理效率和内存使用
- 在实时系统中，双指针的线性时间复杂度非常重要
- 在大数据处理中，双指针可以减少内存使用

注意:
- 这是教学实现，工业级实现可能会有更多优化
- 双指针的关键在于选择合适的指针移动策略
"""


def two_sum_sorted(nums, target):
    """
    两数之和 - 有序数组
    问题: 在有序数组中找到两个数，使它们的和等于目标值
    双指针策略: 左右指针，根据和与目标值的大小调整指针位置
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    left, right = 0, len(nums) - 1
    
    while left < right:
        current_sum = nums[left] + nums[right]
        
        if current_sum == target:
            return [left, right]
        elif current_sum < target:
            left += 1  # 和太小，左指针右移
        else:
            right -= 1  # 和太大，右指针左移
    
    return []  # 没有找到


def reverse_string(s):
    """
    反转字符串
    问题: 反转给定的字符串
    双指针策略: 左右指针，交换对应位置的字符
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    # 转换为列表以便修改
    s = list(s)
    left, right = 0, len(s) - 1
    
    while left < right:
        # 交换左右指针指向的字符
        s[left], s[right] = s[right], s[left]
        left += 1
        right -= 1
    
    return ''.join(s)


def is_palindrome(s):
    """
    回文判断
    问题: 判断给定的字符串是否是回文
    双指针策略: 左右指针，比较对应位置的字符
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    # 过滤非字母数字字符，并转换为小写
    filtered = ''.join(c.lower() for c in s if c.isalnum())
    
    left, right = 0, len(filtered) - 1
    
    while left < right:
        if filtered[left] != filtered[right]:
            return False
        left += 1
        right -= 1
    
    return True


def remove_element(nums, val):
    """
    移除元素
    问题: 移除数组中等于val的元素，返回新数组的长度
    双指针策略: 快慢指针，快指针遍历数组，慢指针记录有效元素位置
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    slow = 0
    
    for fast in range(len(nums)):
        if nums[fast] != val:
            nums[slow] = nums[fast]
            slow += 1
    
    return slow


def remove_duplicates(nums):
    """
    移除有序数组中的重复元素
    问题: 移除有序数组中的重复元素，返回新数组的长度
    双指针策略: 快慢指针，快指针遍历数组，慢指针记录非重复元素位置
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    if not nums:
        return 0
    
    slow = 1  # 第一个元素一定是唯一的
    
    for fast in range(1, len(nums)):
        if nums[fast] != nums[fast - 1]:
            nums[slow] = nums[fast]
            slow += 1
    
    return slow


def merge_sorted_arrays(nums1, m, nums2, n):
    """
    合并两个有序数组
    问题: 将nums2合并到nums1中，使nums1成为一个有序数组
    双指针策略: 从后向前遍历，比较两个数组的元素，将较大的元素放到nums1的末尾
    时间复杂度: O(m + n)
    空间复杂度: O(1)
    """
    # 从后向前遍历
    p1, p2 = m - 1, n - 1
    p = m + n - 1
    
    while p1 >= 0 and p2 >= 0:
        if nums1[p1] > nums2[p2]:
            nums1[p] = nums1[p1]
            p1 -= 1
        else:
            nums1[p] = nums2[p2]
            p2 -= 1
        p -= 1
    
    # 处理nums2中剩余的元素
    while p2 >= 0:
        nums1[p] = nums2[p2]
        p2 -= 1
        p -= 1


# 链表节点类
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def detect_cycle(head):
    """
    检测链表中的环
    问题: 检测链表中是否存在环，如果存在，返回环的入口节点
    双指针策略: 快慢指针，快指针每次移动两步，慢指针每次移动一步
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    if not head or not head.next:
        return None
    
    slow = fast = head
    
    # 检测环是否存在
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        
        if slow == fast:
            # 存在环，寻找环的入口
            slow = head
            while slow != fast:
                slow = slow.next
                fast = fast.next
            return slow
    
    return None

def find_middle(head):
    """
    寻找链表的中间节点
    问题: 找到链表的中间节点
    双指针策略: 快慢指针，快指针每次移动两步，慢指针每次移动一步
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    if not head:
        return None
    
    slow = fast = head
    
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    
    return slow

def remove_nth_from_end(head, n):
    """
    删除链表的倒数第n个节点
    问题: 删除链表的倒数第n个节点
    双指针策略: 快慢指针，快指针先走n步，然后快慢指针同时移动
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    # 创建哑节点，简化边界情况
    dummy = ListNode(0, head)
    slow = fast = dummy
    
    # 快指针先走n步
    for _ in range(n):
        fast = fast.next
    
    # 快慢指针同时移动，直到快指针到达链表末尾
    while fast.next:
        slow = slow.next
        fast = fast.next
    
    # 删除慢指针的下一个节点
    slow.next = slow.next.next
    
    return dummy.next


def partition_list(head, x):
    """
    分隔链表
    问题: 将链表分隔为两部分，小于x的节点在前，大于等于x的节点在后
    双指针策略: 使用两个虚拟头节点，分别收集小于x和大于等于x的节点
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    # 创建两个虚拟头节点
    less_head = ListNode(0)
    greater_head = ListNode(0)
    less = less_head
    greater = greater_head
    
    # 遍历链表，将节点分配到不同的链表
    while head:
        if head.val < x:
            less.next = head
            less = less.next
        else:
            greater.next = head
            greater = greater.next
        head = head.next
    
    # 连接两个链表
    greater.next = None
    less.next = greater_head.next
    
    return less_head.next


# 错误示例与常见误区
def incorrect_two_sum():
    """
    错误示例：两数之和的错误实现
    问题：使用暴力解法，时间复杂度为 O(n²)
    """
    def brute_force_two_sum(nums, target):
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n):
                if nums[i] + nums[j] == target:
                    return [i, j]
        return []
    
    nums = [2, 7, 11, 15]
    target = 9
    
    import time
    start = time.time()
    result1 = brute_force_two_sum(nums, target)
    end = time.time()
    print(f"暴力解法结果: {result1}，耗时: {end - start:.6f}秒")
    
    start = time.time()
    result2 = two_sum_sorted(nums, target)
    end = time.time()
    print(f"双指针解法结果: {result2}，耗时: {end - start:.6f}秒")

def incorrect_remove_duplicates():
    """
    错误示例：移除重复元素的错误实现
    问题：没有利用数组有序的特性，使用了额外的空间
    """
    def faulty_remove_duplicates(nums):
        seen = set()
        result = []
        for num in nums:
            if num not in seen:
                seen.add(num)
                result.append(num)
        # 这里没有修改原数组，只是返回了新数组
        return len(result)
    
    nums = [1, 1, 2, 2, 3, 4, 4, 5]
    print(f"原数组: {nums}")
    
    correct_length = remove_duplicates(nums)
    print(f"正确解法后数组: {nums[:correct_length]}，长度: {correct_length}")
    
    nums = [1, 1, 2, 2, 3, 4, 4, 5]
    faulty_length = faulty_remove_duplicates(nums)
    print(f"错误解法后数组: {nums}，长度: {faulty_length}")


def main():
    """
    示例运行
    """
    # 测试两数之和
    print("=== 两数之和 ===")
    nums = [2, 7, 11, 15]
    target = 9
    print(f"数组: {nums}，目标值: {target}")
    print(f"结果: {two_sum_sorted(nums, target)}")
    
    # 测试反转字符串
    print("\n=== 反转字符串 ===")
    s = "hello"
    print(f"原字符串: {s}")
    print(f"反转后: {reverse_string(s)}")
    
    # 测试回文判断
    print("\n=== 回文判断 ===")
    test_cases = ["A man, a plan, a canal: Panama", "race a car"]
    for test in test_cases:
        print(f"'{test}' 是回文: {is_palindrome(test)}")
    
    # 测试移除元素
    print("\n=== 移除元素 ===")
    nums = [3, 2, 2, 3]
    val = 3
    print(f"原数组: {nums}，要移除的值: {val}")
    length = remove_element(nums, val)
    print(f"移除后数组: {nums[:length]}，长度: {length}")
    
    # 测试移除重复元素
    print("\n=== 移除重复元素 ===")
    nums = [1, 1, 2, 2, 3, 4, 4, 5]
    print(f"原数组: {nums}")
    length = remove_duplicates(nums)
    print(f"移除后数组: {nums[:length]}，长度: {length}")
    
    # 测试合并两个有序数组
    print("\n=== 合并两个有序数组 ===")
    nums1 = [1, 2, 3, 0, 0, 0]
    m = 3
    nums2 = [2, 5, 6]
    n = 3
    print(f"nums1: {nums1}，m: {m}")
    print(f"nums2: {nums2}，n: {n}")
    merge_sorted_arrays(nums1, m, nums2, n)
    print(f"合并后: {nums1}")
    
    # 测试链表相关功能
    print("\n=== 链表相关测试 ===")
    # 创建一个有环的链表
    head = ListNode(3)
    head.next = ListNode(2)
    head.next.next = ListNode(0)
    head.next.next.next = ListNode(-4)
    head.next.next.next.next = head.next  # 环的入口是2
    
    cycle_node = detect_cycle(head)
    print(f"链表是否有环: {'是' if cycle_node else '否'}")
    if cycle_node:
        print(f"环的入口值: {cycle_node.val}")
    
    # 创建一个无环的链表
    head2 = ListNode(1)
    head2.next = ListNode(2)
    head2.next.next = ListNode(3)
    head2.next.next.next = ListNode(4)
    head2.next.next.next.next = ListNode(5)
    
    middle = find_middle(head2)
    print(f"链表中间节点值: {middle.val}")
    
    # 删除倒数第2个节点
    new_head = remove_nth_from_end(head2, 2)
    print("删除倒数第2个节点后的链表:")
    current = new_head
    while current:
        print(current.val, end=" -> ")
        current = current.next
    print("None")
    
    # 测试错误示例
    print("\n=== 错误示例测试 ===")
    incorrect_two_sum()
    incorrect_remove_duplicates()


if __name__ == "__main__":
    main()


"""
性能分析:
- 两数之和:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，不需要额外空间
  - 缺点: 要求数组有序

- 反转字符串:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，原地操作

- 回文判断:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，不需要额外空间

- 移除元素:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，原地操作

- 移除重复元素:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，原地操作
  - 缺点: 要求数组有序

- 合并两个有序数组:
  - 时间复杂度: O(m + n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，原地操作

- 检测链表中的环:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，不需要额外空间

- 寻找链表的中间节点:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，只需要一次遍历

- 删除链表的倒数第n个节点:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，只需要一次遍历

- 分隔链表:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，只需要一次遍历

工程应用场景:
1. 数组处理:
   - 有序数组的查找: 如两数之和、三数之和
   - 数组去重: 如移除重复元素
   - 数组修改: 如移除元素、合并有序数组

2. 链表处理:
   - 环检测: 如检测链表中的环
   - 链表遍历: 如寻找中间节点、删除倒数第n个节点
   - 链表操作: 如分隔链表、合并链表

3. 字符串处理:
   - 字符串反转: 如反转字符串
   - 回文判断: 如验证回文串
   - 字符串匹配: 如双指针在KMP算法中的应用

4. 排序算法:
   - 归并排序: 合并两个有序数组的步骤
   - 快速排序: 分区操作中的指针移动

5. 滑动窗口:
   - 子数组问题: 如最长无重复子串
   - 子字符串问题: 如最小覆盖子串

架构视角总结:
- 双指针技巧在系统设计中的价值:
  - 时间复杂度优化: 将 O(n²) 优化到 O(n)
  - 空间复杂度优化: 不需要额外的存储空间
  - 代码简洁性: 代码逻辑清晰，易于理解和维护

- 在实时系统中:
  - 线性时间复杂度: 适合处理实时数据流
  - 内存效率: 不需要额外的内存空间

- 在大数据处理中:
  - 流式处理: 可以处理无法一次性加载到内存的数据
  - 并行处理: 双指针思想可以扩展到多线程处理

- 注意事项:
  - 指针移动策略: 需要根据具体问题选择合适的指针移动策略
  - 边界条件: 需要仔细处理边界情况，如空数组、空链表等
  - 数据结构特性: 某些双指针技巧依赖于数据结构的特性，如有序数组

面试问法:
1. 解释双指针技巧的基本原理和适用场景
2. 两数之和问题的双指针解决方案
3. 如何使用双指针检测链表中的环
4. 如何使用双指针寻找链表的中间节点
5. 移除有序数组中重复元素的双指针实现
6. 合并两个有序数组的双指针实现
7. 回文判断的双指针实现
8. 双指针技巧与滑动窗口的关系

延伸学习建议:
1. 学习滑动窗口技巧，这是双指针的扩展应用
2. 学习双指针在链表中的更多应用，如链表的归并、排序等
3. 了解双指针在其他数据结构中的应用，如二叉树的遍历
4. 实践项目：实现一个基于双指针的高效字符串处理库
5. 研究双指针在并行计算中的应用
6. 学习如何在实际系统中平衡双指针的简洁性和性能
"""
