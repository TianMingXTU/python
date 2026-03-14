"""
文件名: 16_lru_cache.py
主题: LRU Cache（工程型数据结构：哈希表 + 双向链表）

LRU 的工程实现是经典组合：dict 负责 O(1) 定位，doubly linked list 负责 O(1) 顺序维护与淘汰。
它的价值在于把缓存命中路径变成稳定的常数操作，从而稳定尾延迟。

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, Optional, TypeVar


K = TypeVar("K")
V = TypeVar("V")


@dataclass
class _Node(Generic[K, V]):
    key: K
    value: V
    prev: Optional["_Node[K, V]"] = None
    next: Optional["_Node[K, V]"] = None


class LRUCache(Generic[K, V]):
    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity 必须为正数")
        self.capacity = capacity
        self.map: dict[K, _Node[K, V]] = {}

        # 使用哨兵节点简化边界：head <-> ... <-> tail
        self.head: _Node[K, V] = _Node(key=cast_k(), value=cast_v())
        self.tail: _Node[K, V] = _Node(key=cast_k(), value=cast_v())
        self.head.next = self.tail
        self.tail.prev = self.head
        # 概念：Sentinel Node（哨兵节点）与双向链表边界
        # 定义：哨兵是永远存在的虚拟节点，用来避免处理“空链表/首尾插入删除”的大量边界分支。
        # 作用：head/tail 作为固定边界，真实节点永远插在 head 与 tail 之间，使 add/remove 逻辑统一。
        # 关联：这是工程数据结构常见技巧；在并发版本中，统一的指针更新也更利于做锁粒度设计（仍需同步）。
        # 数据流：初始化创建 head/tail 并互相连接 -> 后续 _add_to_front/_remove 只改邻接指针，不需要判断 None 边界。

    def __len__(self) -> int:
        return len(self.map)

    def get(self, key: K) -> Optional[V]:
        # 概念：Cache Hit Promotion（命中提升）
        # 定义：LRU 的“最近使用”由访问更新：命中后要把条目移动到链表头部，表示最新。
        # 作用：get 命中时调用 _move_to_front，保证后续淘汰的是“最久未使用”的尾部节点。
        # 关联：命中路径的常数时间对尾延迟关键；如果这里是 O(n)（例如用列表找位置），缓存反而会放大延迟。
        # 数据流：key -> dict 查到 node -> 从链表原位置摘除 -> 插到 head 后 -> 返回 node.value。
        node = self.map.get(key)
        if node is None:
            return None
        self._move_to_front(node)
        return node.value

    def put(self, key: K, value: V) -> None:
        node = self.map.get(key)
        if node is not None:
            node.value = value
            self._move_to_front(node)
            return

        if len(self.map) >= self.capacity:
            self._evict_lru()

        new_node = _Node(key=key, value=value)
        self.map[key] = new_node
        self._add_to_front(new_node)
        # 概念：Eviction（淘汰）与写路径成本
        # 定义：当容量满时必须移除一个条目；LRU 规则是移除最久未使用（链表尾部）。
        # 作用：put 在新增 key 时先判断容量，必要时 _evict_lru；然后把新节点加入头部作为“最新”。
        # 关联：生产缓存通常还会有 TTL/size-based eviction/采样等，LRU 只是策略之一；写路径需要考虑锁竞争与批量淘汰。
        # 数据流：put(key,value) -> 若已存在则更新并提升 -> 否则若满则淘汰尾 -> 创建新节点写入 dict -> 插入链表头部。

    def _add_to_front(self, node: _Node[K, V]) -> None:
        # 插入到 head 后面（最新位置）
        first = self.head.next
        assert first is not None
        node.prev = self.head
        node.next = first
        self.head.next = node
        first.prev = node

    def _remove(self, node: _Node[K, V]) -> None:
        p, n = node.prev, node.next
        assert p is not None and n is not None
        p.next = n
        n.prev = p
        node.prev = node.next = None

    def _move_to_front(self, node: _Node[K, V]) -> None:
        self._remove(node)
        self._add_to_front(node)

    def _evict_lru(self) -> None:
        # 淘汰 tail 前面的那个节点（最旧）
        lru = self.tail.prev
        assert lru is not None and lru is not self.head
        self._remove(lru)
        self.map.pop(lru.key, None)
        # 概念：LRU Victim（淘汰受害者）选择
        # 定义：在 LRU 链表中，尾部节点代表“最近最久未被访问”的条目，是淘汰的自然候选。
        # 作用：这里通过 tail.prev O(1) 定位 victim，先从链表摘除，再从 dict 删除索引，保持两者一致性。
        # 关联：工程里最容易出错的是“链表与索引不同步”导致悬挂节点/内存泄漏；并发下更需要原子地维护这两份结构。
        # 数据流：读 tail.prev 得到 lru -> _remove 改指针断链 -> dict.pop(lru.key) 移除索引 -> 完成一次淘汰。

    def debug_order(self) -> list[K]:
        # 从新到旧输出 key 顺序，便于观察
        out: list[K] = []
        cur = self.head.next
        while cur is not None and cur is not self.tail:
            out.append(cur.key)
            cur = cur.next
        return out


def cast_k() -> K:  # type: ignore[valid-type]
    # 仅用于创建哨兵节点，不参与 map
    return None  # type: ignore[return-value]


def cast_v() -> V:  # type: ignore[valid-type]
    return None  # type: ignore[return-value]


def demo_lru() -> None:
    print("\n=== LRU Cache 可运行示例 ===")
    cache: LRUCache[str, str] = LRUCache(capacity=3)
    cache.put("a", "A")
    cache.put("b", "B")
    cache.put("c", "C")
    print("初始化顺序(新->旧):", cache.debug_order())

    print("get('a') ->", cache.get("a"))
    print("访问 a 后顺序:", cache.debug_order())

    cache.put("d", "D")  # 触发淘汰最旧的 b? 访问后顺序应为 a,c,b? 实际旧为 b
    print("put('d') 后顺序:", cache.debug_order())
    print("get('b') ->", cache.get("b"), "(应为 None，因为被淘汰)")

    cache.put("c", "C2")  # 更新并提升为最新
    print("更新 c 后顺序:", cache.debug_order())

    print("架构联想：真实缓存还会加 TTL、并发控制、分片、热点保护、预取等。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 以为 LRU 一定提升命中率：对一次性扫描流量，LRU 会被刷爆。")
    print("2) 忽略并发：多线程下链表与 map 需要同步，否则会断链或丢数据。")
    print("3) 只做本地缓存不做失效策略：分布式环境会引入一致性与陈旧读问题。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- LRU 是缓存系统的基础组件：用空间换取时延与成本。")
    print("- 经典组合：哈希表（定位）+ 双向链表（顺序维护），这是工程数据结构的代表。")
    print("- 面试常问：LRU 如何做到 O(1)？为什么需要双向链表？有哪些替代策略（LFU/ARC）？")


def main() -> None:
    demo_lru()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
