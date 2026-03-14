"""
文件名: 02_virtual_memory_intro.py
主题: 虚拟内存的动机与基本概念（简化演示）

学习目标:
1. 理解虚拟地址/物理地址的区分与“每进程独立地址空间”
2. 理解页/页表/缺页异常与局部性原理的直觉
3. 用极简映射演示“地址翻译”的概念

注意:
- 教学示意：Python 无法直接操纵真实页表，本文件用字典模拟映射思想
"""

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class PageTable:
    """
    简化页表：记录虚拟页号 -> 物理帧号
    """
    map: Dict[int, int]

    def translate(self, vaddr: int, page_size: int) -> Optional[int]:
        vpn = vaddr // page_size
        off = vaddr % page_size
        if vpn not in self.map:
            return None
        pfn = self.map[vpn]
        paddr = pfn * page_size + off
        return paddr


def demo_translation():
    page_size = 4096
    pt = PageTable(map={0: 5, 1: 2, 3: 9})  # 虚拟页 0->物理帧5，1->2，3->9
    for v in [0, 123, 4096, 8000, 16384]:
        p = pt.translate(v, page_size)
        if p is None:
            print(f"vaddr={v} 缺页（未映射）")
        else:
            print(f"vaddr={v} -> paddr={p}")


if __name__ == "__main__":
    demo_translation()
