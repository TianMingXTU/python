"""
文件名: 05_lock_deadlock_livelock_starvation.py
主题: 同步与互斥：锁、死锁、活锁、饥饿（高并发系统必修）

本文件以“竞态 -> 加锁 -> 死锁/活锁/饥饿”逐步演示并发正确性与代价。
注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import threading
import time


def demo_race_condition() -> None:
    print("\n=== 竞态条件：没有锁的共享写入会出错 ===")
    counter = 0
    loops = 50_000

    def worker() -> None:
        nonlocal counter
        for _ in range(loops):
            # 这不是原子操作：读-改-写之间可能被打断
            # 概念：Read-Modify-Write（读-改-写）与原子性
            # 定义：把读/计算/写回作为一个不可分割的原子步骤，否则多线程交错会覆盖更新。
            # 作用：示例中 counter+=1 在并发下可能丢失增量，体现竞态。
            # 关联：原子性与内存模型/锁/原子指令相关；正确性优先于性能。
            # 数据流：线程读取 counter -> 计算 +1 -> 可能被切走 -> 另一线程写回 -> 当前线程再写回覆盖 -> 丢增量。
            counter += 1

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    expected = loops * 4
    print(f"counter={counter}, expected={expected}")
    print("说明：结果可能等于 expected，也可能偏小（取决于调度与解释器实现）。")
    print("架构联想：不要依赖‘偶然正确’，并发正确性必须显式设计与验证。")


def demo_lock_fix() -> None:
    print("\n=== 加锁修复：正确性换取一定成本 ===")
    counter = 0
    loops = 50_000
    lock = threading.Lock()

    def worker() -> None:
        nonlocal counter
        for _ in range(loops):
            with lock:
                counter += 1
                # 概念：Critical Section（临界区）
                # 定义：对共享状态的读写必须互斥执行的代码区域。
                # 作用：with lock 包裹自增，保证并发下只有一个线程执行该块。
                # 关联：临界区越大串行化越严重；要控制范围与持锁时长。
                # 数据流：线程尝试获取锁 -> 获得锁进入临界区 -> 修改 counter -> 退出块自动释放锁。

    threads = [threading.Thread(target=worker) for _ in range(4)]
    start = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    cost = time.perf_counter() - start

    expected = loops * 4
    print(f"counter={counter}, expected={expected}, time={cost:.6f}s")
    print("解释：锁保证互斥，但会引入竞争与串行化，影响吞吐与尾延迟。")


def demo_deadlock() -> None:
    print("\n=== 死锁示例：互相等待导致无进展 ===")
    lock_a = threading.Lock()
    lock_b = threading.Lock()

    def t1() -> None:
        with lock_a:
            time.sleep(0.05)
            with lock_b:
                pass

    def t2() -> None:
        with lock_b:
            time.sleep(0.05)
            with lock_a:
                pass
        # 概念：Deadlock（死锁）的四个必要条件
        # 定义：互斥、占有且等待、不剥夺、循环等待；一旦形成循环等待，系统无进展。
        # 作用：t1/t2 以相反顺序持锁，增加循环等待概率。
        # 关联：治理常见方法是全局锁顺序、尝试加锁+超时、细化锁粒度。
        # 数据流：t1 获 lock_a -> 睡眠 -> 等 lock_b；t2 获 lock_b -> 睡眠 -> 等 lock_a -> 双方互等。

    a = threading.Thread(target=t1, daemon=True)
    b = threading.Thread(target=t2, daemon=True)
    a.start()
    b.start()
    a.join(timeout=0.2)
    b.join(timeout=0.2)

    if a.is_alive() or b.is_alive():
        print("检测到死锁倾向：线程在 timeout 内未结束（演示用）。")
        print("治理策略：统一加锁顺序、锁分层、细化锁粒度、用 try-lock + 超时避免无限等待。")
    else:
        print("本次未触发死锁（调度偶然），可重复运行观察。")


def demo_livelock() -> None:
    print("\n=== 活锁示例：双方不断让步但没有进展 ===")
    # 两个人都“礼貌让路”，结果谁也过不去：系统在忙但无进展
    left = threading.Lock()
    right = threading.Lock()

    progress = {"a": 0, "b": 0}

    def polite(name: str, first: threading.Lock, second: threading.Lock) -> None:
        for _ in range(1000):
            got_first = first.acquire(timeout=0.001)
            if not got_first:
                continue
            try:
                got_second = second.acquire(timeout=0.001)
                if got_second:
                    try:
                        progress[name] += 1
                        return
                    finally:
                        second.release()
                # 没拿到第二把锁就立刻释放第一把锁并重试：这可能造成双方一直相互“礼让”
            finally:
                first.release()

    a = threading.Thread(target=polite, args=("a", left, right))
    b = threading.Thread(target=polite, args=("b", right, left))
    a.start()
    b.start()
    a.join(timeout=0.2)
    b.join(timeout=0.2)

    print("progress:", progress)
    if progress["a"] == 0 and progress["b"] == 0:
        print("可能出现活锁：双方都在重试但没有进展（受调度影响，可多运行几次观察）。")
    else:
        print("本次有线程取得进展，但活锁风险依旧存在。")

    print("治理策略：随机退避(backoff)、优先级/仲裁、限制重试次数、统一资源获取顺序。")


def demo_starvation() -> None:
    print("\n=== 饥饿示例：不公平导致某些任务长期得不到资源 ===")
    lock = threading.Lock()
    stop = threading.Event()
    stats = {"high": 0, "low": 0}

    def high_priority() -> None:
        while not stop.is_set():
            with lock:
                stats["high"] += 1
            # 高优线程几乎不休息，持续抢锁

    def low_priority() -> None:
        while not stop.is_set():
            acquired = lock.acquire(timeout=0.001)
            if not acquired:
                continue
            try:
                stats["low"] += 1
            finally:
                lock.release()
            time.sleep(0.0005)  # 低优线程更“谦让”

    t_high = threading.Thread(target=high_priority)
    t_low = threading.Thread(target=low_priority)
    t_high.start()
    t_low.start()
    time.sleep(0.2)
    stop.set()
    t_high.join()
    t_low.join()
    print("stats:", stats)
    print("解释：如果资源调度不公平，低优任务可能长期得不到执行机会。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 并发正确性是底线：竞态会导致数据错、钱错、权限错。")
    print("- 性能问题常常也是锁问题：锁竞争带来切换、抖动与尾延迟。")
    print("- 治理思路：减少共享、缩小临界区、分片、消息化、超时与监控。")


def main() -> None:
    demo_race_condition()
    demo_lock_fix()
    demo_deadlock()
    demo_livelock()
    demo_starvation()
    architect_summary()


if __name__ == "__main__":
    main()
