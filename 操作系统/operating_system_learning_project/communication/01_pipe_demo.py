"""
文件名: 01_pipe_demo.py
主题: 进程间通信：multiprocessing.Pipe 基础

学习目标:
1. 使用 Pipe 在父子进程间传递消息（双向）
2. 观察进程隔离下的受控通信
3. 对比 Queue 的多生产者多消费者场景
"""

import multiprocessing as mp
import time


def child(conn):
    conn.send(("hello", time.time()))
    msg = conn.recv()
    conn.send(("child_got", msg))
    conn.close()


if __name__ == "__main__":
    parent_conn, child_conn = mp.Pipe()
    p = mp.Process(target=child, args=(child_conn,))
    p.start()

    tag, ts = parent_conn.recv()
    print("[parent] 收到:", tag, ts)
    parent_conn.send("ack")
    tag2, msg = parent_conn.recv()
    print("[parent] 收到:", tag2, msg)
    p.join()
