"""
文件名: 02_queue_demo.py
主题: 进程/线程通信入门：multiprocessing.Queue 与基础生产者-消费者

学习目标:
1. 理解为什么需要通信：进程隔离导致共享变复杂
2. 用 Queue 在进程间传递消息；在线程间共享变量并用队列解耦
3. 认识条件同步与背压的基本思想

核心概念详解:
- IPC(进程间通信): 管道、队列、共享内存、消息队列、套接字等
- multiprocessing.Queue: 基于管道/序列化的进程安全队列
- 线程通信: 共享内存简单但需谨慎，Queue/Condition/Events 可简化同步

工程意义:
- 解耦生产/消费速率，避免阻塞与资源爆炸
- 通过队列实现跨组件异步与缓冲，提升系统韧性
"""

import time
import threading
import multiprocessing as mp


def mp_producer(q: mp.Queue, n: int):
    for i in range(n):
        q.put(("task", i))
        time.sleep(0.01)
    q.put(("done", None))


def mp_consumer(q: mp.Queue):
    count = 0
    while True:
        typ, val = q.get()
        if typ == "done":
            break
        # 模拟处理
        count += 1
    print(f"[子进程消费者] 处理任务数: {count}")


def thread_producer(q: "queue.Queue", n: int):
    import queue
    for i in range(n):
        q.put(i)
    q.put(None)  # 结束标记


def thread_consumer(q: "queue.Queue"):
    import queue
    total = 0
    while True:
        item = q.get()
        if item is None:
            break
        total += item
    print(f"[线程消费者] 累加结果: {total}")


def demo_multiprocessing_queue():
    print("=== 进程间 Queue 通信 ===")
    q: mp.Queue = mp.Queue()
    p_prod = mp.Process(target=mp_producer, args=(q, 50))
    p_cons = mp.Process(target=mp_consumer, args=(q,))
    p_prod.start(); p_cons.start()
    p_prod.join(); p_cons.join()


def demo_thread_queue():
    print("\n=== 线程间 Queue 通信 ===")
    import queue
    q = queue.Queue()
    t_prod = threading.Thread(target=thread_producer, args=(q, 100))
    t_cons = threading.Thread(target=thread_consumer, args=(q,))
    t_prod.start(); t_cons.start()
    t_prod.join(); t_cons.join()


if __name__ == "__main__":
    demo_multiprocessing_queue()
    demo_thread_queue()
    print("\n思考：进程隔离为何让通信复杂？为何线程通信虽简单却更危险（竞态）？")
