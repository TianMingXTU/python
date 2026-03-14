"""
文件名: 03_paging_simulation.py
主题: 分页、页表与缺页的简化模拟

学习目标:
1. 用 Python 模拟页表、缺页异常与装入页面
2. 演示局部性原理：连续访问较少缺页，随机访问缺页更多
3. 为页面置换实验做铺垫
"""

import random
from collections import deque


class PagingSim:
    def __init__(self, num_frames: int, page_size: int = 4096):
        self.page_size = page_size
        self.frames = [None] * num_frames  # 物理帧当前装载的虚拟页
        self.page_table = {}  # 虚拟页 -> 物理帧号
        self.fifo = deque()   # 简单用 FIFO 管理置换
        self.faults = 0

    def access(self, vaddr: int):
        vpn = vaddr // self.page_size
        if vpn in self.page_table:
            # 命中
            return True
        # 缺页
        self.faults += 1
        if None in self.frames:
            # 还有空帧
            idx = self.frames.index(None)
            self.frames[idx] = vpn
            self.page_table[vpn] = idx
            self.fifo.append(vpn)
        else:
            # 置换 FIFO 头部
            old = self.fifo.popleft()
            old_frame = self.page_table.pop(old)
            self.frames[old_frame] = vpn
            self.page_table[vpn] = old_frame
            self.fifo.append(vpn)
        return False


def locality_pattern(n=1000, run_len=32):
    """
    局部性访问：每次在一个小范围内多次访问，然后切换到新的小范围。
    """
    addrs = []
    base = 0
    for _ in range(n // run_len):
        base = random.randrange(0, 1000) * 4096
        for i in range(run_len):
            addrs.append(base + (i % 8) * 128)  # 小范围波动
    return addrs


def random_pattern(n=1000):
    return [random.randrange(0, 1000 * 4096) for _ in range(n)]


if __name__ == "__main__":
    sim = PagingSim(num_frames=8, page_size=4096)
    addrs = locality_pattern()
    for a in addrs: sim.access(a)
    print(f"[局部性] 缺页次数: {sim.faults} / {len(addrs)}")

    sim2 = PagingSim(num_frames=8, page_size=4096)
    addrs2 = random_pattern()
    for a in addrs2: sim2.access(a)
    print(f"[随机]   缺页次数: {sim2.faults} / {len(addrs2)}")
    print("观察：局部性访问的缺页次数显著更低（同等帧数）。")
