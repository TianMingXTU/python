# 算法与数据结构工程项目 - 系统架构师视角

## 项目介绍

这是一个专为系统架构师设计的算法与数据结构学习工程。本项目不是简单的算法题解集合，而是从工程实践、系统设计、性能权衡和真实应用场景的角度，系统地讲解算法与数据结构知识。

## 为什么系统架构师必须学习算法与数据结构

1. **性能瓶颈识别**：理解算法复杂度是识别系统性能瓶颈的基础
2. **架构设计决策**：许多架构决策本质上是算法和数据结构的选择
3. **系统扩展性**：良好的算法选择直接影响系统的可扩展性
4. **技术选型依据**：理解底层原理才能做出合理的技术选型
5. **问题建模能力**：将复杂业务问题抽象为算法问题的能力

## 项目模块说明

### 1. 基础概念 (fundamentals/)
- **01_what_is_algorithm.py**：算法与数据结构基础概念
- **02_time_and_space_complexity.py**：时间与空间复杂度分析
- **03_recursion_vs_iteration.py**：递归与迭代的工程应用

### 2. 基础数据结构 (basic_data_structures/)
- **01_array.py**：数组及其应用
- **02_linked_list.py**：链表（单链表、双链表）
- **03_stack.py**：栈及其应用
- **04_queue.py**：队列及其应用
- **05_hash_table.py**：哈希表及其应用
- **06_heap.py**：堆及其应用
- **07_tree_basics.py**：树的基本概念和操作
- **08_graph_basics.py**：图的基本概念和表示

### 3. 基础算法 (basic_algorithms/)
- **01_sorting.py**：排序算法（冒泡、选择、插入、快速、归并、堆排序）
- **02_binary_search.py**：二分查找及其变体
- **03_bfs_dfs.py**：广度优先搜索和深度优先搜索
- **04_divide_and_conquer.py**：分治算法（归并排序、快速排序、二分查找等）
- **05_greedy_basics.py**：贪心算法（活动选择、霍夫曼编码等）
- **06_dynamic_programming_basics.py**：动态规划基础（斐波那契、爬楼梯、背包问题等）
- **07_two_pointers.py**：双指针技术（两数之和、回文检查等）
- **08_sliding_window.py**：滑动窗口技术（最长无重复子串、最小窗口子串等）

### 4. 工程型数据结构 (engineering_structures/)
- **01_lru_cache.py**：LRU缓存实现
- **02_lfu_cache.py**：LFU缓存实现
- **03_bloom_filter.py**：布隆过滤器实现
- **04_skip_list.py**：跳表实现
- **05_consistent_hashing.py**：一致性哈希实现
- **06_ring_buffer.py**：环形缓冲区实现
- **07_priority_queue.py**：优先级队列实现

### 5. 图算法与系统建模 (graph_and_modeling/)
- **01_topological_sort.py**：拓扑排序算法
- **02_cycle_detection.py**：环检测算法
- **03_shortest_path_basics.py**：最短路径算法（Dijkstra、Bellman-Ford、Floyd-Warshall）

### 6. 概率型与近似数据结构 (probabilistic_structures/)
- **01_bloom_filter_revisit.py**：布隆过滤器深入分析
- **02_hyperloglog_intro.py**：HyperLogLog基数估计
- **03_count_min_sketch_intro.py**：Count-Min Sketch频率估计

### 7. 系统设计中的常见算法 (system_algorithms/)
- **01_rate_limiter_fixed_window.py**：固定窗口限流算法
- **02_rate_limiter_sliding_window.py**：滑动窗口限流算法
- **03_rate_limiter_token_bucket.py**：令牌桶限流算法
- **04_load_balancing_round_robin.py**：轮询负载均衡算法
- **05_load_balancing_consistent_hash.py**：一致性哈希负载均衡算法
- **06_scheduler_with_heap.py**：基于堆的任务调度器

### 8. 小型系统案例 (mini_projects/)
- **01_lru_cache_system.py**：LRU缓存系统实现
- **02_task_scheduler.py**：完整任务调度系统
- **03_consistent_hash_router.py**：一致性哈希路由器
- **04_bloom_filter_demo.py**：布隆过滤器演示系统
- **05_rate_limiter_demo.py**：限流器演示系统
- **06_priority_queue_demo.py**：优先级队列演示系统

### 9. 架构笔记 (architecture_notes/)
- **01_why_architect_needs_algorithm.md**：为什么架构师需要算法知识
- **02_algorithm_in_cache_system.md**：算法在缓存系统中的应用
- **03_algorithm_in_distributed_system.md**：算法在分布式系统中的应用

## 推荐学习顺序

1. **基础概念**：先理解复杂度分析和基本概念
2. **基础数据结构**：掌握各种数据结构的原理和应用
3. **基础算法**：学习经典算法思想
4. **工程型数据结构**：重点理解工程中常用的高级数据结构
5. **系统算法**：了解系统设计中的算法应用
6. **小型系统案例**：通过实践巩固知识
7. **架构笔记**：从架构师视角思考算法应用

## 如何运行每个示例

1. 进入对应目录
2. 直接运行 Python 文件：`python 文件名.py`
3. 观察输出结果，阅读代码中的详细注释

## 如何阅读代码中的概念讲解

每个代码文件都包含：
- 文件级概念讲解（顶部多行字符串）
- 核心概念详解
- 相关概念说明
- 复杂度分析
- 工程意义
- 架构关联
- 代码实现（基础实现和改进实现）
- 示例运行
- 错误示例和常见误区
- 面试问法和延伸学习建议

## 重点内容

- **偏基础**：基础概念、基础数据结构、基础算法
- **偏工程实践**：工程型数据结构、系统算法、小型系统案例

## 算法迁移到实际系统

- **缓存系统**：LRU、LFU、TTL 策略
- **数据库**：索引结构、查询优化
- **调度系统**：优先级队列、任务调度
- **网关**：限流算法、负载均衡
- **分布式系统**：一致性哈希、去重、幂等性

## 推荐继续学习的方向

1. **深入学习分布式系统算法**
2. **研究机器学习中的算法**
3. **学习实时系统中的算法应用**
4. **探索区块链中的算法原理**
5. **参与开源项目，实践算法应用**

## 项目目标

本项目的目标是帮助你：
- 不仅理解算法原理，更理解其工程价值
- 不仅能写出正确的算法，更能在系统设计中正确应用
- 不仅应对面试，更能解决实际系统问题
- 从系统架构师的视角思考算法与数据结构

希望这个项目能成为你系统架构学习之旅的重要伙伴！