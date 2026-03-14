"""
文件名: 02_lock_demo.py
主题: 互斥锁的正确用法与性能权衡

学习目标:
1. 在共享计数器上使用 Lock，观察正确性与性能
2. 对比粗粒度锁与细粒度锁思路（概念）
3. 认识锁持有时间对吞吐的影响
"""

import threading
import time

N = 300_000
counter = 0
lock = threading.Lock()


def add_with_lock_sleep():
    """
    模拟“持锁做复杂工作”的反例：持锁时间长，降低并发。
    """
    global counter
    for _ in range(N):
        with lock:
            counter += 1
            if counter % 50_000 == 0:
                # 模拟重操作（仅为演示；真实代码应将耗时操作移出临界区）
                time.sleep(0.0001)


def add_with_lock_fast():
    """
    正确示例：将临界区缩短到最小，只做必要的共享数据更新。
    """
    global counter
    for _ in range(N):
        with lock:
            counter += 1


def run(fn):
    global counter
    counter = 0
    t1 = threading.Thread(target=fn)
    t2 = threading.Thread(target=fn)
    t0 = time.perf_counter()
    t1.start(); t2.start()
    t1.join(); t2.join()
    dt = (time.perf_counter() - t0) * 1000
    print(f"{fn.__name__}: 结果={counter}, 耗时 ~ {dt:.1f} ms")


if __name__ == "__main__":
    run(add_with_lock_sleep)
    run(add_with_lock_fast)
    print("结论：缩小临界区可减少锁竞争，提升吞吐。")
