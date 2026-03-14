"""
文件名: 04_page_replacement_demo.py
主题: 页面置换算法对比（FIFO vs LRU）的简化模拟

学习目标:
1. 在固定帧数下比较 FIFO 与 LRU 的缺页次数
2. 用访问序列展示局部性下 LRU 的优势
3. 明确教学模拟与真实内核算法的差异
"""

from collections import deque, OrderedDict
import random


def fifo_faults(pages, frames):
    q = deque()
    in_mem = set()
    faults = 0
    for p in pages:
        if p not in in_mem:
            faults += 1
            if len(in_mem) < frames:
                in_mem.add(p)
                q.append(p)
            else:
                old = q.popleft()
                in_mem.remove(old)
                in_mem.add(p)
                q.append(p)
        else:
            # 命中不改变顺序
            pass
    return faults


def lru_faults(pages, frames):
    cache = OrderedDict()
    faults = 0
    for p in pages:
        if p in cache:
            cache.move_to_end(p)  # 更新最近使用
        else:
            faults += 1
            if len(cache) >= frames:
                cache.popitem(last=False)  # 淘汰最久未使用
            cache[p] = True
    return faults


def locality_pages(n=200, window=8, domain=64):
    """
    局部性访问序列：在小窗口内反复访问，然后偶尔跳转到新窗口
    """
    seq = []
    base = 0
    for i in range(n):
        if i % 40 == 0:
            base = random.randrange(0, max(1, domain - window))
        seq.append(base + random.randrange(0, window))
    return seq


if __name__ == "__main__":
    seq = locality_pages()
    frames = 8
    f_fifo = fifo_faults(seq, frames)
    f_lru = lru_faults(seq, frames)
    print(f"FIFO 缺页: {f_fifo}, LRU 缺页: {f_lru}（局部性场景下 LRU 往往更优）")
