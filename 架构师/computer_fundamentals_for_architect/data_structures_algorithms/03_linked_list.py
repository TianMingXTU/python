"""
文件名: 03_linked_list.py
主题: 链表（指针结构、插入删除代价、与数组的工程权衡）

本文件实现一个最小单链表，重点建立工程直觉：
- 链表的“快”来自：已定位到节点时，插入/删除只改引用（O(1)）
- 链表的“慢”来自：定位本身通常要从头扫描（O(n)），且局部性较差
- 工程上常见组合：hash table 做定位 + linked list 做顺序维护（如 LRU）

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, Optional


@dataclass
class Node:
    value: int
    next: Optional["Node"] = None
    # 概念：Pointer/Reference（指针/引用）与 Next Link
    # 定义：链表节点通过 next 引用指向后继节点，从而把离散分布的节点连接成逻辑序列。
    # 作用：next 是结构性的“连接点”，插入/删除的本质就是改动若干个 next 引用。
    # 关联：与数组连续内存不同，链表更依赖引用跳转，局部性通常更差；在并发下改引用需要同步避免断链/环。
    # 数据流：遍历时从 head 出发 -> 读取 cur.next 跳到下一个节点 -> 直到 next=None 终止。


class SinglyLinkedList:
    def __init__(self) -> None:
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[int]:
        cur = self.head
        while cur is not None:
            yield cur.value
            cur = cur.next

    def append(self, value: int) -> None:
        node = Node(value=value)
        if self.head is None:
            self.head = self.tail = node
        else:
            assert self.tail is not None
            self.tail.next = node
            self.tail = node
        self._size += 1
        # 概念：Tail Pointer（尾指针）优化
        # 定义：尾指针是对链表末尾节点的直接引用，用于把“追加到尾部”从 O(n) 扫描降低到 O(1)。
        # 作用：这里通过 self.tail.next=node 直接挂接新节点，并更新 tail，使 append 不需要遍历整条链表。
        # 关联：很多工程队列结构都会保存 head/tail；但并发下需要锁/原子操作，否则 tail 可能指向错误位置。
        # 数据流：创建 node -> 若空表则 head/tail 同指 node -> 否则写 tail.next=node 并 tail=node -> size++。

    def find_first(self, value: int) -> Optional[Node]:
        # 查找必须从头扫描：O(n)
        cur = self.head
        while cur is not None:
            if cur.value == value:
                return cur
            cur = cur.next
        return None
        # 概念：Linear Scan（线性扫描）与定位成本
        # 定义：线性扫描表示必须从头开始逐节点访问直到命中或结束，成本与链表长度成正比。
        # 作用：find_first 展示链表的主要代价：如果缺乏额外索引，定位节点本身就是 O(n)。
        # 关联：这解释了为什么工程里很少用“纯链表”做高性能队列/缓存索引：通常需要 hash table/skip list/tree 来辅助定位。
        # 数据流：cur=head -> 循环比较 cur.value -> 未命中则 cur=cur.next -> 命中返回节点或走到 None 返回空。

    def insert_after(self, prev: Node, value: int) -> None:
        # 已经定位到 prev 后，插入只改指针：O(1)
        node = Node(value=value, next=prev.next)
        prev.next = node
        if self.tail is prev:
            self.tail = node
        self._size += 1
        # 概念：Pointer Splice（指针拼接）
        # 定义：在链表中插入节点的核心是“让新节点指向原后继，再让前驱指向新节点”，只涉及常数次引用修改。
        # 作用：这里把 node.next 指向 prev.next，再把 prev.next 改为 node，完成插入。
        # 关联：单链表插入 O(1) 的前提是“已定位到 prev”；因此系统设计常把“定位”交给索引结构来做。
        # 数据流：输入 prev/value -> 构造 node(next=prev.next) -> prev.next=node -> 若 prev 是 tail 则 tail=node -> size++。

    def delete_after(self, prev: Node) -> Optional[int]:
        # 删除 prev 后面的节点：O(1)
        target = prev.next
        if target is None:
            return None
        prev.next = target.next
        if self.tail is target:
            self.tail = prev
        self._size -= 1
        return target.value
        # 概念：Unlink（摘链/删除）与悬挂引用
        # 定义：删除节点是把前驱的 next 指向目标的 next，使目标节点不再被链表引用（随后由 GC/引用计数回收）。
        # 作用：这里通过 prev.next=target.next 在 O(1) 时间“跳过” target，并维护 tail。
        # 关联：现实系统里若还有外部索引（例如 dict[value]=node），必须同步更新，否则会形成“索引指向已删除节点”的悬挂引用。
        # 数据流：prev -> 取 target=prev.next -> 若为空直接返回 -> prev.next 指向 target.next -> 维护 tail/size -> 返回被删除节点的值。

    def to_list(self) -> list[int]:
        return list(self)


def demo_basic_operations() -> None:
    print("\n=== 链表基础操作（可运行示例） ===")
    ll = SinglyLinkedList()
    for i in range(5):
        ll.append(i)
    print("初始链表:", ll.to_list())

    node2 = ll.find_first(2)
    assert node2 is not None
    ll.insert_after(node2, 99)
    print("在 2 后插入 99:", ll.to_list())

    deleted = ll.delete_after(node2)
    print(f"删除 2 后的节点: {deleted}, 当前链表:", ll.to_list())


def demo_architecture_pattern_hash_plus_list() -> None:
    print("\n=== 架构模式：哈希表 + 链表（定位 + O(1) 修改） ===")
    # 这是很多工程结构的经典组合：哈希表负责“快速定位”，链表负责“快速调整顺序”
    # 典型案例：LRU Cache（哈希表定位 key -> 节点，双向链表维护访问顺序）
    #
    # 这里用简化示意：我们把 value -> node 的映射当作“索引”，从而避免 O(n) 查找
    ll = SinglyLinkedList()
    index: dict[int, Node] = {}
    for v in [10, 20, 30]:
        ll.append(v)
    cur = ll.head
    while cur is not None:
        index[cur.value] = cur
        cur = cur.next
    # 概念：Index (hash table) + List（索引 + 顺序结构）
    # 定义：用 hash table 把 key 映射到节点位置，以 O(1) 定位；用链表维护访问顺序或队列顺序，以 O(1) 改动结构。
    # 作用：index 在这里充当“定位器”，让 insert_after 不再需要 find_first 的 O(n) 扫描。
    # 关联：LRU Cache 是经典落地：dict[key]=node + 双向链表维护最近使用顺序；很多调度/队列也会组合“索引+链表”实现可删除/可移动元素。
    # 数据流：先构建链表 -> 遍历链表把 value->node 写入 index -> 后续通过 index[20] 直接拿到 node20 -> O(1) 修改链表结构。

    # 现在我们可以 O(1) 拿到“节点位置”
    node20 = index[20]
    ll.insert_after(node20, 25)
    print("使用索引定位 20 并插入 25:", ll.to_list())
    print("提醒：现实系统里需要维护索引一致性（插入/删除时更新 index），否则会产生悬挂引用。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 以为链表“插入删除很快”就适合做队列：如果没有定位手段，仍需要 O(n) 找位置。")
    print("2) 忽略局部性：链表节点分散，cache 友好性差，常数因子可能非常大。")
    print("3) 在多线程场景下随意改指针：需要同步，否则很容易出现断链/环/悬挂引用。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 链表的价值不是“万能”，而是与索引结构配合，解决特定的顺序维护问题。")
    print("- 纯链表在高吞吐系统里并不常见：更常见的是数组/环形缓冲区 + 批处理。")
    print("- 看到某个组件需要频繁调整顺序（如 LRU、调度队列），要想到链表（尤其是双向链表）。")


def main() -> None:
    demo_basic_operations()
    demo_architecture_pattern_hash_plus_list()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
