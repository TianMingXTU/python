"""
文件名: 03_thread_communication.py
主题: 线程通信：Event、Condition 与超时

学习目标:
1. 使用 Event 通知线程开始/停止
2. 使用 Condition 等待资源可用
3. 观察超时避免永久等待
"""

import threading
import time

start_evt = threading.Event()
stop_evt = threading.Event()
cond = threading.Condition()
resource_ready = False


def worker():
    print("[worker] 等待开始信号")
    start_evt.wait()
    print("[worker] 开始工作，等待资源就绪...")
    with cond:
        while not resource_ready:
            if not cond.wait(timeout=0.5):
                print("[worker] 超时仍未就绪，继续等待/可做超时处理")
        print("[worker] 资源就绪，执行任务")
    while not stop_evt.is_set():
        time.sleep(0.05)
    print("[worker] 收到停止信号，退出")


if __name__ == "__main__":
    t = threading.Thread(target=worker)
    t.start()
    time.sleep(0.3)
    print("[main] 发出开始信号")
    start_evt.set()
    time.sleep(0.6)
    with cond:
        # 设置资源就绪并通知
        globals()["resource_ready"] = True
        cond.notify_all()
    time.sleep(0.3)
    print("[main] 发出停止信号")
    stop_evt.set()
    t.join()
