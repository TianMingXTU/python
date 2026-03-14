"""
文件名: 07_virtual_memory_page_table_sim.py
主题: 内存管理：虚拟内存、页表（概念演示）、缺页与 TLB 直觉

本文件以小页与小 TLB 容量模拟“地址翻译 -> TLB 命中/缺页 -> 落盘”的数据路径。
注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass


@dataclass(frozen=True)
class AccessResult:
    vaddr: int
    page: int
    offset: int
    paddr: int
    tlb_hit: bool
    page_fault: bool


class PageTableSim:
    def __init__(self, page_size: int = 4096, tlb_capacity: int = 8) -> None:
        self.page_size = page_size
        self.page_table: dict[int, int] = {}  # vpn -> pfn
        self.next_pfn = 0
        self.tlb: "OrderedDict[int, int]" = OrderedDict()  # vpn -> pfn
        self.tlb_capacity = tlb_capacity

    def _vpn_offset(self, vaddr: int) -> tuple[int, int]:
        vpn = vaddr // self.page_size
        off = vaddr % self.page_size
        return vpn, off

    def _tlb_get(self, vpn: int) -> tuple[bool, int | None]:
        if vpn in self.tlb:
            pfn = self.tlb.pop(vpn)
            self.tlb[vpn] = pfn  # LRU
            # 概念：TLB (Translation Lookaside Buffer)
            # 定义：地址翻译的缓存，保存最近使用的 vpn->pfn 映射。
            # 作用：命中时避免访问多级页表，大幅降低翻译开销。
            # 关联：TLB 容量小且代价高，良好的局部性设计能提升命中。
            # 数据流：检测命中 -> 把键移到末尾维持 LRU -> 返回 pfn。
            return True, pfn
        return False, None

    def _tlb_put(self, vpn: int, pfn: int) -> None:
        if vpn in self.tlb:
            self.tlb.pop(vpn)
        self.tlb[vpn] = pfn
        if len(self.tlb) > self.tlb_capacity:
            self.tlb.popitem(last=False)
            # 概念：LRU Eviction（最近最少使用淘汰）
            # 定义：缓存满时淘汰最久未被访问的项。
            # 作用：近似最大化命中率，模拟真实 TLB 的局部性利用。
            # 关联：工程上 LRU/Clock/NRU 等策略常见；不同策略权衡复杂度与命中。
            # 数据流：插入新映射 -> 超出容量 -> popitem(last=False) 淘汰字典首项（最久未用）。

    def access(self, vaddr: int) -> AccessResult:
        vpn, off = self._vpn_offset(vaddr)

        tlb_hit, pfn = self._tlb_get(vpn)
        page_fault = False
        if pfn is None:
            # TLB miss：查页表
            if vpn not in self.page_table:
                # 缺页：分配一个物理页框（模拟“从磁盘调入”）
                page_fault = True
                self.page_table[vpn] = self.next_pfn
                self.next_pfn += 1
            pfn = self.page_table[vpn]
            self._tlb_put(vpn, pfn)

        paddr = pfn * self.page_size + off
        return AccessResult(
            vaddr=vaddr,
            page=vpn,
            offset=off,
            paddr=paddr,
            tlb_hit=tlb_hit,
            page_fault=page_fault,
        )
        # 概念：Page Fault（缺页）与地址翻译数据流
        # 定义：访问的虚拟页不在内存需调入；在本模拟中用分配新 pfn 代表调页。
        # 作用：体现缺页/翻译对延迟的影响，并通过 TLB 减少重复开销。
        # 关联：真实系统还涉及换页、脏页回写、IO 调度；架构上要控制工作集。
        # 数据流：vaddr -> 分解出 vpn/off -> TLB 查找 -> miss 则查页表/可能缺页 -> 得到 pfn -> 组装 paddr -> 返回访问结果。


def demo_page_table_and_tlb() -> None:
    print("\n=== 虚拟内存/页表/TLB（概念模拟可运行示例） ===")
    sim = PageTableSim(page_size=16, tlb_capacity=4)  # 用小页便于观察
    addrs = [
        0, 1, 2,  # 同一页，应该缺页一次
        17, 18,   # 新页
        0, 1,     # 回到第一页（可能 TLB hit）
        33, 34,   # 新页
        49,       # 新页，可能挤掉旧的 TLB 项
        0,        # 再访问第一页，可能 TLB miss
    ]

    for a in addrs:
        r = sim.access(a)
        print(
            f"vaddr={r.vaddr:>3} -> vpn={r.page:>2}, off={r.offset:>2}, "
            f"paddr={r.paddr:>3}, tlb_hit={r.tlb_hit}, page_fault={r.page_fault}"
        )
    print("TLB 当前内容(vpn->pfn):", list(sim.tlb.items()))

    print("解释：")
    print("- 缺页(page_fault) 代表该页首次访问，需要调入（真实系统很慢）。")
    print("- TLB 命中能避免频繁查页表，是性能关键。")
    print("- 工作集太大导致 TLB/内存频繁抖动，会放大尾延迟。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 以为‘内存够大就没事’：关键是工作集是否能稳定驻留在内存/缓存里。")
    print("2) 忽略缺页代价：一次缺页可能比数百万次 CPU 指令还慢。")
    print("3) 误把内存抖动当成应用 bug：很多 P99 抖动来自换页/NUMA/GC。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 虚拟内存提供隔离与抽象，但也引入缺页与翻译开销。")
    print("- 架构设计要关注工作集与局部性：缓存、批处理、数据布局都会影响缺页与尾延迟。")
    print("- 面试常问：虚拟内存为什么需要？页表做什么？TLB 是什么？缺页为什么慢？")


def main() -> None:
    demo_page_table_and_tlb()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
