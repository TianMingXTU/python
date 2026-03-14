"""
文件名: 04_producer_consumer.py
主题: 生产者-消费者（条件变量 vs 队列）

学习目标:
1. 使用 Condition 实现经典生产者-消费者，理解等待/通知机制
2. 使用 Queue 简化实现，对比两者的工程复杂度
3. 掌握背压与缓冲的基本思想
"""

import threading
from collections import deque
import time
import queue


# 方式一：Condition + 手写缓冲
buf = deque()
MAX_BUF = 5
cond = threading.Condition()


def producer_cond(n=10):
    for i in range(n):
        with cond:
            while len(buf) >= MAX_BUF:
                cond.wait()  # 缓冲满，等待消费者
            buf.append(f"item-{i}")
            cond.notify()   # 通知消费者
        time.sleep(0.02)
    with cond:
        buf.append(None)    # 结束标志
        cond.notify()


def consumer_cond():
    while True:
        with cond:
            while not buf:
                cond.wait()
            item = buf.popleft()
            cond.notify()
        if item is None:
            break
        # 处理 item
        time.sleep(0.03)
    print("[Condition] 消费结束")


# 方式二：Queue（更工程化）
def producer_queue(q: "queue.Queue", n=10):
    for i in range(n):
        q.put(f"item-{i}")
        time.sleep(0.01)
    q.put(None)


def consumer_queue(q: "queue.Queue"):
    while True:
        item = q.get()
        if item is None:
            break
        time.sleep(0.02)
    print("[Queue] 消费结束")


if __name__ == "__main__":
    print("=== Condition 版本 ===")
    t1 = threading.Thread(target=producer_cond)
    t2 = threading.Thread(target=consumer_cond)
    t1.start(); t2.start()
    t1.join(); t2.join()

    print("\n=== Queue 版本 ===")
    q = queue.Queue(maxsize=5)
    t3 = threading.Thread(target=producer_queue, args=(q,))
    t4 = threading.Thread(target=consumer_queue, args=(q,))
    t3.start(); t4.start()
    t3.join(); t4.join()
    print("对比：Queue 内置同步与背压，更适合工程使用。")
