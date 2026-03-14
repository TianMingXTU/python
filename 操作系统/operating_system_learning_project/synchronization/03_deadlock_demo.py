"""
文件名: 03_deadlock_demo.py
主题: 死锁演示与避免（一致加锁顺序）

学习目标:
1. 构造两把锁+相反加锁顺序的死锁
2. 通过统一加锁顺序/尝试锁/超时等方法避免死锁
3. 理解死锁四条件与工程规避策略
"""

import threading
import time

lock_a = threading.Lock()
lock_b = threading.Lock()


def deadlock_worker_1():
    with lock_a:
        time.sleep(0.05)
        # 试图获取 lock_b
        with lock_b:
            pass


def deadlock_worker_2():
    with lock_b:
        time.sleep(0.05)
        # 试图获取 lock_a
        with lock_a:
            pass


def demo_deadlock():
    """
    错误示例：不同线程以不同顺序获取两把锁，极易形成死锁。
    注意：为避免脚本永久卡住，设置 join 超时并提示。
    """
    t1 = threading.Thread(target=deadlock_worker_1, daemon=True)
    t2 = threading.Thread(target=deadlock_worker_2, daemon=True)
    t1.start(); t2.start()
    t1.join(timeout=0.5); t2.join(timeout=0.5)
    if t1.is_alive() or t2.is_alive():
        print("[演示] 发生死锁：两个线程相互等待对方释放锁。")


def avoid_deadlock_worker(order="ab"):
    """
    正确示例：统一加锁顺序（按资源全序，比如名称顺序）
    """
    first, second = (lock_a, lock_b) if order == "ab" else (lock_b, lock_a)
    with first:
        time.sleep(0.05)
        with second:
            pass


def demo_avoid_deadlock():
    t1 = threading.Thread(target=avoid_deadlock_worker, args=("ab",))
    t2 = threading.Thread(target=avoid_deadlock_worker, args=("ab",))
    t1.start(); t2.start()
    t1.join(); t2.join()
    print("[修复] 统一加锁顺序后，不会形成死锁。")


if __name__ == "__main__":
    demo_deadlock()
    demo_avoid_deadlock()
