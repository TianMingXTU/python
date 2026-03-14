"""
文件名: 08_sliding_window.py
主题: 滑动窗口技巧 (Sliding Window Technique)

学习目标:
1. 理解滑动窗口技巧的基本原理和思想
2. 掌握经典滑动窗口问题的实现
3. 理解滑动窗口技巧在系统设计中的应用

核心概念详解:
- 滑动窗口技巧: 一种使用双指针在数组或字符串上维护一个可变大小的窗口，以解决子数组或子字符串问题的方法
- 固定窗口: 窗口大小固定，通过同时移动左右指针来滑动窗口
- 可变窗口: 窗口大小可变，通过移动右指针扩大窗口，移动左指针缩小窗口
- 窗口边界: 左指针和右指针定义了窗口的边界

相关概念:
- 双指针: 滑动窗口是双指针的一种扩展应用
- 哈希表: 常用于在滑动窗口中记录元素出现的次数
- 滑动窗口最大值: 使用单调队列等数据结构优化
- 时间复杂度优化: 滑动窗口通常用于将时间复杂度从 O(n²) 优化到 O(n)

复杂度分析:
- 时间复杂度: 通常为 O(n)，其中 n 是数组或字符串的长度
- 空间复杂度: 通常为 O(k)，其中 k 是窗口大小或字符集大小
- 最坏情况: 与时间复杂度相同

工程意义:
- 在字符串处理中应用（如子串查找、字符串匹配）
- 在数组处理中应用（如子数组求和、子数组最大值）
- 在网络流量分析中应用（如流量监控、异常检测）
- 在缓存系统中应用（如缓存窗口、LRU缓存）

架构关联:
- 影响系统的处理效率和内存使用
- 在实时系统中，滑动窗口的线性时间复杂度非常重要
- 在流处理系统中，滑动窗口是核心概念之一

注意:
- 这是教学实现，工业级实现可能会有更多优化
- 滑动窗口的关键在于选择合适的窗口大小和移动策略
"""

from collections import defaultdict, deque


def length_of_longest_substring(s):
    """
    最长无重复子串
    问题: 找到字符串中最长的无重复字符的子串长度
    滑动窗口策略: 当遇到重复字符时，移动左指针到重复字符的下一个位置
    时间复杂度: O(n)
    空间复杂度: O(k)，k是字符集大小
    """
    char_map = {}  # 存储字符及其最后出现的位置
    left = 0
    max_length = 0
    
    for right in range(len(s)):
        # 如果字符已经在窗口中，移动左指针
        if s[right] in char_map and char_map[s[right]] >= left:
            left = char_map[s[right]] + 1
        
        # 更新字符的位置
        char_map[s[right]] = right
        
        # 更新最大长度
        max_length = max(max_length, right - left + 1)
    
    return max_length

def min_window(s, t):
    """
    最小覆盖子串
    问题: 找到s中包含t所有字符的最小子串
    滑动窗口策略: 右指针扩大窗口直到包含所有字符，左指针缩小窗口直到不包含所有字符
    时间复杂度: O(n)
    空间复杂度: O(k)，k是字符集大小
    """
    if not s or not t:
        return ""
    
    # 统计t中每个字符的出现次数
    t_count = defaultdict(int)
    for char in t:
        t_count[char] += 1
    
    # 需要匹配的字符数
    required = len(t_count)
    # 当前匹配的字符数
    formed = 0
    # 窗口中的字符计数
    window_counts = defaultdict(int)
    
    left = 0
    min_len = float('inf')
    min_window = ""
    
    for right in range(len(s)):
        char = s[right]
        window_counts[char] += 1
        
        # 如果当前字符在t中，且计数达到了t中的要求
        if char in t_count and window_counts[char] == t_count[char]:
            formed += 1
        
        # 当窗口包含所有t中的字符时，尝试缩小窗口
        while left <= right and formed == required:
            char = s[left]
            
            # 更新最小窗口
            if right - left + 1 < min_len:
                min_len = right - left + 1
                min_window = s[left:right+1]
            
            # 缩小窗口
            window_counts[char] -= 1
            if char in t_count and window_counts[char] < t_count[char]:
                formed -= 1
            
            left += 1
    
    return min_window

def min_sub_array_len(target, nums):
    """
    长度最小的子数组
    问题: 找到和大于等于target的最短子数组长度
    滑动窗口策略: 右指针扩大窗口直到和大于等于target，左指针缩小窗口直到和小于target
    时间复杂度: O(n)
    空间复杂度: O(1)
    """
    n = len(nums)
    if n == 0:
        return 0
    
    left = 0
    current_sum = 0
    min_len = float('inf')
    
    for right in range(n):
        current_sum += nums[right]
        
        # 当和大于等于target时，尝试缩小窗口
        while current_sum >= target:
            min_len = min(min_len, right - left + 1)
            current_sum -= nums[left]
            left += 1
    
    return min_len if min_len != float('inf') else 0

def max_sliding_window(nums, k):
    """
    滑动窗口最大值
    问题: 找到所有大小为k的滑动窗口中的最大值
    滑动窗口策略: 使用单调队列维护窗口中的最大值
    时间复杂度: O(n)
    空间复杂度: O(k)
    """
    if not nums:
        return []
    
    n = len(nums)
    if k == 1:
        return nums
    
    # 单调队列，存储的是索引，对应的值单调递减
    deq = deque()
    result = []
    
    for i in range(n):
        # 移除队列中超出窗口范围的元素
        while deq and deq[0] < i - k + 1:
            deq.popleft()
        
        # 移除队列中小于当前元素的元素，保持队列单调递减
        while deq and nums[deq[-1]] < nums[i]:
            deq.pop()
        
        # 将当前元素加入队列
        deq.append(i)
        
        # 当窗口形成后，记录最大值
        if i >= k - 1:
            result.append(nums[deq[0]])
    
    return result

def check_inclusion(s1, s2):
    """
    字符串的排列
    问题: 检查s2是否包含s1的排列
    滑动窗口策略: 固定窗口大小为s1的长度，检查窗口内的字符计数是否与s1相同
    时间复杂度: O(n)
    空间复杂度: O(k)，k是字符集大小
    """
    if len(s1) > len(s2):
        return False
    
    # 统计s1中每个字符的出现次数
    s1_count = [0] * 26
    for char in s1:
        s1_count[ord(char) - ord('a')] += 1
    
    # 初始化窗口
    window_count = [0] * 26
    for i in range(len(s1)):
        window_count[ord(s2[i]) - ord('a')] += 1
    
    # 检查初始窗口
    if window_count == s1_count:
        return True
    
    # 滑动窗口
    for i in range(len(s1), len(s2)):
        # 移除左边界的字符
        window_count[ord(s2[i - len(s1)]) - ord('a')] -= 1
        # 添加右边界的字符
        window_count[ord(s2[i]) - ord('a')] += 1
        # 检查窗口
        if window_count == s1_count:
            return True
    
    return False

def find_anagrams(s, p):
    """
    找到所有字母异位词
    问题: 找到s中所有p的字母异位词的起始索引
    滑动窗口策略: 固定窗口大小为p的长度，检查窗口内的字符计数是否与p相同
    时间复杂度: O(n)
    空间复杂度: O(k)，k是字符集大小
    """
    if len(p) > len(s):
        return []
    
    # 统计p中每个字符的出现次数
    p_count = [0] * 26
    for char in p:
        p_count[ord(char) - ord('a')] += 1
    
    # 初始化窗口
    window_count = [0] * 26
    for i in range(len(p)):
        window_count[ord(s[i]) - ord('a')] += 1
    
    result = []
    # 检查初始窗口
    if window_count == p_count:
        result.append(0)
    
    # 滑动窗口
    for i in range(len(p), len(s)):
        # 移除左边界的字符
        window_count[ord(s[i - len(p)]) - ord('a')] -= 1
        # 添加右边界的字符
        window_count[ord(s[i]) - ord('a')] += 1
        # 检查窗口
        if window_count == p_count:
            result.append(i - len(p) + 1)
    
    return result

def longest_repeating_character_replacement(s, k):
    """
    最长重复字符替换
    问题: 替换最多k个字符，使得到的字符串中最长重复字符的长度
    滑动窗口策略: 扩大窗口直到需要替换的字符数超过k，然后缩小窗口
    时间复杂度: O(n)
    空间复杂度: O(k)，k是字符集大小
    """
    char_count = defaultdict(int)
    left = 0
    max_count = 0  # 当前窗口中出现次数最多的字符的次数
    max_length = 0
    
    for right in range(len(s)):
        char_count[s[right]] += 1
        max_count = max(max_count, char_count[s[right]])
        
        # 需要替换的字符数 = 窗口大小 - 最多字符的次数
        # 如果需要替换的字符数超过k，缩小窗口
        while right - left + 1 - max_count > k:
            char_count[s[left]] -= 1
            left += 1
        
        max_length = max(max_length, right - left + 1)
    
    return max_length


# 错误示例与常见误区
def incorrect_sliding_window():
    """
    错误示例：滑动窗口的错误实现
    问题：没有正确处理窗口的移动，导致时间复杂度退化为 O(n²)
    """
    def faulty_length_of_longest_substring(s):
        max_length = 0
        for i in range(len(s)):
            seen = set()
            current_length = 0
            for j in range(i, len(s)):
                if s[j] not in seen:
                    seen.add(s[j])
                    current_length += 1
                    max_length = max(max_length, current_length)
                else:
                    break
        return max_length
    
    s = "abcabcbb"
    import time
    start = time.time()
    result1 = faulty_length_of_longest_substring(s)
    end = time.time()
    print(f"暴力解法结果: {result1}，耗时: {end - start:.6f}秒")
    
    start = time.time()
    result2 = length_of_longest_substring(s)
    end = time.time()
    print(f"滑动窗口解法结果: {result2}，耗时: {end - start:.6f}秒")

def incorrect_max_sliding_window():
    """
    错误示例：滑动窗口最大值的错误实现
    问题：每次都遍历窗口内的元素找最大值，时间复杂度为 O(nk)
    """
    def faulty_max_sliding_window(nums, k):
        if not nums:
            return []
        result = []
        for i in range(len(nums) - k + 1):
            window = nums[i:i+k]
            result.append(max(window))
        return result
    
    nums = [1, 3, -1, -3, 5, 3, 6, 7]
    k = 3
    
    import time
    start = time.time()
    result1 = faulty_max_sliding_window(nums, k)
    end = time.time()
    print(f"暴力解法结果: {result1}，耗时: {end - start:.6f}秒")
    
    start = time.time()
    result2 = max_sliding_window(nums, k)
    end = time.time()
    print(f"单调队列解法结果: {result2}，耗时: {end - start:.6f}秒")


def main():
    """
    示例运行
    """
    # 测试最长无重复子串
    print("=== 最长无重复子串 ===")
    s = "abcabcbb"
    print(f"字符串: {s}")
    print(f"最长无重复子串长度: {length_of_longest_substring(s)}")
    
    # 测试最小覆盖子串
    print("\n=== 最小覆盖子串 ===")
    s = "ADOBECODEBANC"
    t = "ABC"
    print(f"字符串s: {s}")
    print(f"字符串t: {t}")
    print(f"最小覆盖子串: {min_window(s, t)}")
    
    # 测试长度最小的子数组
    print("\n=== 长度最小的子数组 ===")
    nums = [2, 3, 1, 2, 4, 3]
    target = 7
    print(f"数组: {nums}")
    print(f"目标值: {target}")
    print(f"最小子数组长度: {min_sub_array_len(target, nums)}")
    
    # 测试滑动窗口最大值
    print("\n=== 滑动窗口最大值 ===")
    nums = [1, 3, -1, -3, 5, 3, 6, 7]
    k = 3
    print(f"数组: {nums}")
    print(f"窗口大小: {k}")
    print(f"滑动窗口最大值: {max_sliding_window(nums, k)}")
    
    # 测试字符串的排列
    print("\n=== 字符串的排列 ===")
    s1 = "ab"
    s2 = "eidbaooo"
    print(f"s1: {s1}")
    print(f"s2: {s2}")
    print(f"s2是否包含s1的排列: {check_inclusion(s1, s2)}")
    
    # 测试找到所有字母异位词
    print("\n=== 找到所有字母异位词 ===")
    s = "cbaebabacd"
    p = "abc"
    print(f"s: {s}")
    print(f"p: {p}")
    print(f"字母异位词的起始索引: {find_anagrams(s, p)}")
    
    # 测试最长重复字符替换
    print("\n=== 最长重复字符替换 ===")
    s = "AABABBA"
    k = 1
    print(f"字符串: {s}")
    print(f"最大替换次数: {k}")
    print(f"最长重复字符长度: {longest_repeating_character_replacement(s, k)}")
    
    # 测试错误示例
    print("\n=== 错误示例测试 ===")
    incorrect_sliding_window()
    incorrect_max_sliding_window()


if __name__ == "__main__":
    main()


"""
性能分析:
- 最长无重复子串:
  - 时间复杂度: O(n)
  - 空间复杂度: O(k)，k是字符集大小
  - 优点: 线性时间复杂度，不需要额外空间

- 最小覆盖子串:
  - 时间复杂度: O(n)
  - 空间复杂度: O(k)，k是字符集大小
  - 优点: 线性时间复杂度，能找到最小覆盖子串

- 长度最小的子数组:
  - 时间复杂度: O(n)
  - 空间复杂度: O(1)
  - 优点: 线性时间复杂度，不需要额外空间

- 滑动窗口最大值:
  - 时间复杂度: O(n)
  - 空间复杂度: O(k)
  - 优点: 线性时间复杂度，使用单调队列优化

- 字符串的排列:
  - 时间复杂度: O(n)
  - 空间复杂度: O(k)，k是字符集大小
  - 优点: 线性时间复杂度，使用固定窗口

- 找到所有字母异位词:
  - 时间复杂度: O(n)
  - 空间复杂度: O(k)，k是字符集大小
  - 优点: 线性时间复杂度，使用固定窗口

- 最长重复字符替换:
  - 时间复杂度: O(n)
  - 空间复杂度: O(k)，k是字符集大小
  - 优点: 线性时间复杂度，巧妙利用了最大字符计数

工程应用场景:
1. 字符串处理:
   - 子串查找: 如最小覆盖子串、字符串的排列
   - 文本分析: 如查找重复模式、统计词频
   - 网络协议: 如HTTP头部解析、数据包处理

2. 数组处理:
   - 子数组问题: 如长度最小的子数组、滑动窗口最大值
   - 数据流分析: 如实时数据统计、异常检测
   - 信号处理: 如数字信号滤波、特征提取

3. 网络流量分析:
   - 流量监控: 如滑动窗口内的流量统计
   - 异常检测: 如检测流量突变
   - 带宽管理: 如流量整形、拥塞控制

4. 缓存系统:
   - 缓存窗口: 如最近访问的数据窗口
   - LRU缓存: 滑动窗口思想的应用
   - 缓存预热: 预测可能访问的数据

5. 实时系统:
   - 实时监控: 如系统指标的滑动窗口统计
   - 事件处理: 如滑动时间窗口内的事件聚合
   - 传感器数据: 如温度、湿度等数据的滑动平均

架构视角总结:
- 滑动窗口技巧在系统设计中的价值:
  - 时间复杂度优化: 将 O(n²) 优化到 O(n)
  - 空间复杂度优化: 不需要存储所有中间状态
  - 实时处理: 适合处理流式数据

- 在分布式系统中:
  - 分布式滑动窗口: 跨节点的滑动窗口计算
  - 数据聚合: 多个节点数据的滑动窗口聚合
  - 负载均衡: 基于滑动窗口的流量预测

- 在流处理系统中:
  - 窗口操作: 如Apache Flink、Kafka Streams中的窗口操作
  - 事件时间处理: 基于事件时间的滑动窗口
  - 状态管理: 滑动窗口的状态存储和恢复

- 注意事项:
  - 窗口大小的选择: 需要根据具体问题选择合适的窗口大小
  - 边界条件: 需要仔细处理边界情况，如空数组、空字符串等
  - 数据结构选择: 对于特定问题，需要选择合适的数据结构（如单调队列）

面试问法:
1. 解释滑动窗口技巧的基本原理和适用场景
2. 最长无重复子串的滑动窗口解决方案
3. 最小覆盖子串的滑动窗口解决方案
4. 滑动窗口最大值的实现，如何优化时间复杂度
5. 字符串的排列问题的滑动窗口解决方案
6. 如何使用滑动窗口解决子数组求和问题
7. 滑动窗口技巧与双指针的关系
8. 滑动窗口在系统设计中的应用

延伸学习建议:
1. 学习滑动窗口的高级应用，如多窗口滑动、嵌套窗口等
2. 学习滑动窗口在流处理系统中的实现，如Apache Flink、Kafka Streams
3. 了解滑动窗口在机器学习中的应用，如时间序列预测
4. 实践项目：实现一个基于滑动窗口的实时流量监控系统
5. 研究滑动窗口在分布式系统中的一致性问题
6. 学习如何在实际系统中平衡滑动窗口的精度和性能
"""
