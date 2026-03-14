"""
文件名: 20_ring_buffer.py
主题: Ring Buffer（环形缓冲区：高吞吐队列/缓冲的工程基础）

Ring buffer 用固定容量数组 + head/tail 指针实现 O(1) 入队出队，并利用连续内存获得更好的 cache locality。
本文件演示单线程版本，并展示 overwrite（覆盖旧数据）与拒绝写入两种语义差异。

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, Optional, TypeVar


T = TypeVar("T")


@dataclass
class RingBuffer(Generic[T]):
    capacity: int

    def __post_init__(self) -> None:
        if self.capacity <= 0:
            raise ValueError("capacity 必须为正数")
        self._buf: list[Optional[T]] = [None] * self.capacity
        self._head = 0
        self._tail = 0
        self._size = 0
        # 概念：Head/Tail/Size（读写指针与计数）
        # 定义：head 指向下一次读的位置，tail 指向下一次写的位置；size 记录当前元素个数，用于区分满/空。
        # 作用：用 size 避免 head==tail 时“到底是空还是满”的歧义（另一种做法是预留一个空位）。
        # 关联：在高吞吐管道里，满/空判定错误会导致覆盖未读数据或读到空洞，是非常隐蔽且致命的 bug。
        # 数据流：初始化 head=tail=0,size=0 -> put 写入 buf[tail] 并推进 tail/size -> get 读取 buf[head] 并推进 head/size。

    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self._size == 0

    def is_full(self) -> bool:
        return self._size == self.capacity

    def put(self, item: T, overwrite: bool = False) -> bool:
        # 概念：Backpressure vs Overwrite（背压与覆盖）
        # 定义：满时拒绝写入相当于对上游施加背压；覆盖写入相当于“丢弃最旧数据”，适合日志/监控但不适合可靠消息。
        # 作用：overwrite=False 时满返回 False；overwrite=True 时把新数据写到 tail，并同步推进 head 表示“最旧数据被丢弃”。
        # 关联：架构决策本质是“要延迟还是要丢数据”：背压会增加排队与尾延迟，覆盖会造成数据丢失但延迟更稳。
        # 数据流：put(item) -> 判断是否满 -> 不满则写 buf[tail] 并 tail=(tail+1)%cap,size++ -> 满则按 overwrite 选择拒绝或覆盖推进指针。
        if self.is_full():
            if not overwrite:
                return False
            # 覆盖最旧数据：head 也要前进
            self._buf[self._tail] = item
            self._tail = (self._tail + 1) % self.capacity
            self._head = self._tail
            return True

        self._buf[self._tail] = item
        self._tail = (self._tail + 1) % self.capacity
        self._size += 1
        return True

    def get(self) -> Optional[T]:
        # 概念：Consume（消费）与空洞清理
        # 定义：消费从 head 取出元素并推进 head；清理引用（设为 None）可帮助 GC，避免长时间持有大对象。
        # 作用：这里读出 item 后把槽位设为 None，并更新 head/size。
        # 关联：在生产系统中，ring buffer 常承载大对象或 byte buffer；不清理会造成内存占用被“幽灵引用”拖住。
        # 数据流：若空则返回 None -> 读 buf[head] -> 置空该槽位 -> head=(head+1)%cap,size-- -> 返回 item。
        if self.is_empty():
            return None
        item = self._buf[self._head]
        self._buf[self._head] = None
        self._head = (self._head + 1) % self.capacity
        self._size -= 1
        return item

    def snapshot(self) -> list[T]:
        # 从 head 开始读 size 个元素，返回逻辑顺序
        # 概念：Logical Order（逻辑顺序）与物理环
        # 定义：物理存储是环形数组，逻辑顺序是从 head 开始的连续 size 个元素（可能跨越数组末尾回绕）。
        # 作用：snapshot 用 head 起点与 size 次迭代把逻辑队列顺序抽取出来，便于观察与调试。
        # 关联：真实系统会避免频繁 snapshot（O(n) 拷贝），而是直接在环上批量读取/写入，减少内存复制。
        # 数据流：i=head -> 重复 size 次读取 buf[i] -> i=(i+1)%cap -> 组装 out 并返回。
        out: list[T] = []
        i = self._head
        for _ in range(self._size):
            v = self._buf[i]
            assert v is not None
            out.append(v)
            i = (i + 1) % self.capacity
        return out


def demo_ring_buffer() -> None:
    print("\n=== Ring Buffer 可运行示例 ===")
    rb: RingBuffer[int] = RingBuffer(capacity=4)
    for i in range(4):
        ok = rb.put(i)
        print(f"put({i}) -> {ok}, snapshot={rb.snapshot()}")

    print("put(4)（不覆盖）->", rb.put(4), "snapshot=", rb.snapshot())
    print("put(4)（覆盖）->", rb.put(4, overwrite=True), "snapshot=", rb.snapshot())

    while not rb.is_empty():
        v = rb.get()
        print("get ->", v, "snapshot=", rb.snapshot())

    print("架构联想：生产者/消费者模型里，ring buffer 常用于内存队列与批处理缓冲。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 满/空判定写错：需要 size 或预留空位，否则 head==tail 无法区分满/空。")
    print("2) 多线程直接用单线程 ring：并发下需要原子操作/锁/内存屏障，否则会读到脏数据。")
    print("3) 忽略覆盖语义：覆盖适合日志/监控，不适合需要‘不丢消息’的业务队列。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- Ring buffer 用固定内存提供稳定吞吐，常用于削峰填谷与高频数据管道。")
    print("- 选 overwrite 还是 backpressure（拒绝写入/阻塞）是架构决策：本质是丢数据还是增加延迟。")
    print("- 面试常问：ring buffer 如何区分满与空？为什么适合高性能队列？")


def main() -> None:
    demo_ring_buffer()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
