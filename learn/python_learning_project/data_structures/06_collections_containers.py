"""
文件名: 06_collections_containers.py
主题: collections 常见容器（deque/Counter/defaultdict/namedtuple）

学习目标:
1. 掌握 deque 的双端队列特性及其性能优势
2. 用 Counter 做计数统计（比手写 dict 更少 bug）
3. 理解 defaultdict 的“默认工厂”与聚合场景
4. 了解 namedtuple：轻量不可变记录（老项目常见）

核心概念:
- deque：两端 O(1) push/pop，适合队列/滑动窗口
- Counter：计数器，支持 most_common、加减运算
- defaultdict：缺失 key 自动创建默认值，适合分组聚合
- namedtuple：给 tuple 字段起名字，提高可读性

使用场景:
- 事件队列：任务调度、消息缓冲
- 统计频次：日志分析、词频统计
- 分组聚合：按城市/类别聚合用户列表
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque, namedtuple


def demo_deque() -> None:
    print("=== 1) deque：双端队列 ===")

    q: deque[int] = deque()
    # [概念] deque（双端队列）
    # 定义：collections.deque 是为两端插入/删除优化的序列容器，append/appendleft/pop/popleft 均为 O(1)。
    # 在此处作用：用 deque 作为队列，避免 list.pop(0) 的 O(n) 移动开销。
    # 关联：
    # - queue pattern：生产者/消费者、任务缓冲常用队列抽象；deque 是标准库轻量实现。
    # 数据流：append/appendleft 把元素加入内部块结构 -> popleft 从左端移除并返回 -> q 持续表示当前队列状态。
    q.append(1)
    q.append(2)
    q.appendleft(0)
    print("queue =", q)
    print("popleft =", q.popleft(), "remain =", q)

    # 滑动窗口：固定长度，只保留最近 N 条
    # [概念] sliding window（滑动窗口）
    # 定义：保留序列中最近的 N 个元素的模式；新元素进入时淘汰最旧元素。
    # 在此处作用：deque(maxlen=3) 自动维护窗口大小，append 时超过 maxlen 会自动丢弃左端旧元素。
    # 关联：日志最近 N 条、实时指标最近 N 个点等常见场景。
    # 数据流：每次 window.append(n) -> 若未满直接追加；若已满则先丢弃最旧元素再追加 -> list(window) 展示当前窗口内容。
    window: deque[int] = deque(maxlen=3)
    for n in [10, 11, 12, 13]:
        window.append(n)
        print("window =", list(window))


def demo_counter() -> None:
    print("\n=== 2) Counter：计数 ===")
    text = "banana"
    # [概念] Counter（计数器）
    # 定义：Counter 是 dict 的子类，用元素作为 key、出现次数作为 value，提供 most_common、加减等统计工具。
    # 在此处作用：对字符串按字符统计频次，避免手写“if key in dict”分支，减少漏写初始化的 bug。
    # 关联：
    # - defaultdict(int)：也可做计数，但 Counter 提供更多统计 API，语义更直接。
    # 数据流：遍历 text 的每个字符 -> Counter 内部对 key 的计数递增 -> 返回计数字典结构供后续查询与合并。
    c = Counter(text)
    print("counts =", c)
    print("most_common =", c.most_common(2))

    # Counter 支持相加：合并多批统计结果
    c2 = Counter("bandana")
    print("merge =", c + c2)


def demo_defaultdict() -> None:
    print("\n=== 3) defaultdict：聚合更顺手 ===")
    groups: defaultdict[str, list[str]] = defaultdict(list)
    # [概念] defaultdict default_factory（默认工厂）
    # 定义：defaultdict(factory) 在访问缺失 key 时会调用 factory() 创建默认值并插入 dict，然后返回该值。
    # 在此处作用：groups[city].append(name) 不需要先判断 city 是否存在，天然适合分组聚合。
    # 关联：
    # - setdefault：setdefault 也能实现“缺失即创建”，但 defaultdict 语义更清晰且少写默认值参数。
    # 数据流：遇到新 city -> 触发 factory=list 创建空列表并写入 -> append 修改列表 -> 最终 groups 中每个 city 对应名字列表。
    for name, city in [("alice", "beijing"), ("bob", "shanghai"), ("carol", "beijing")]:
        groups[city].append(name)
    print("groups =", dict(groups))


def demo_namedtuple() -> None:
    print("\n=== 4) namedtuple：轻量记录 ===")
    User = namedtuple("User", ["name", "age"])
    # [概念] namedtuple（具名元组）
    # 定义：namedtuple 生成一个 tuple 子类，为位置字段提供属性访问（u.name/u.age），同时保持不可变与 tuple 兼容性。
    # 在此处作用：把“按索引取值”替换为“按字段名访问”，提升可读性，同时仍可用 u[0] 进行 tuple 风格访问。
    # 关联：
    # - dataclass：更现代、更可扩展的“数据对象”方案（类型检查友好、默认值/方法更自然）。
    # 数据流：namedtuple 工厂生成 User 类 -> User(...) 创建实例（实际是 tuple）-> 属性访问被映射到对应索引读取。
    u = User(name="alice", age=30)
    print("u.name =", u.name, "u.age =", u.age)
    print("u[0] =", u[0], "（仍然是 tuple）")

    # 现代写法：dataclasses.dataclass 通常更好（可类型检查、可扩展）


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 用 list 当队列：pop(0) 是 O(n)，数据量大时会慢
    # 正确：用 deque.popleft()

    # 2) defaultdict 的默认值是“工厂函数”而不是“默认对象”
    # 写成 defaultdict([]) 是错的：[] 不是可调用对象
    try:
        _ = defaultdict([])  # type: ignore[arg-type]
    except TypeError as exc:
        print("错误：defaultdict 需要可调用的默认工厂 ->", exc)


def main() -> None:
    demo_deque()
    demo_counter()
    demo_defaultdict()
    demo_namedtuple()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- deque 适合队列/滑动窗口；list 做队列容易慢。\n"
        "- Counter 适合统计；defaultdict 适合分组聚合。\n"
        "- namedtuple 是“带字段名的 tuple”，现代项目更常用 dataclass。\n"
    )


if __name__ == "__main__":
    main()
