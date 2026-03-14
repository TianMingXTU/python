"""
文件名: 01_blocking_io_demo.py
主题: 阻塞 I/O 的行为与扩展性问题

学习目标:
1. 理解阻塞 I/O：调用在数据就绪前阻塞，线程被挂起
2. 构建单线程阻塞版 echo 服务器，观察串行处理带来的等待
3. 讨论“一连接一线程”与单线程阻塞的扩展性差异

相关概念:
- 同步/阻塞：调用者等待操作完成
- 串行瓶颈：单线程阻塞导致后续连接排队等待

工程意义:
- 阻塞 I/O 简单但扩展性差；高并发需引入多线程/多进程/事件循环
"""

import socket
import threading
import time


def blocking_server_once():
    """
    单线程阻塞服务器：一次只处理一个连接，期间其他连接必须等待。
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    s.listen(5)
    host, port = s.getsockname()
    print(f"[server] 单线程阻塞版监听 {host}:{port}")

    def server_loop():
        # 仅处理两个连接后退出，便于演示
        for _ in range(2):
            conn, addr = s.accept()  # 阻塞等待连接
            print(f"[server] 接入 {addr}，开始阻塞读取...")
            data = conn.recv(1024)   # 阻塞读取
            time.sleep(0.3)          # 模拟处理耗时，期间服务器无法处理其他连接
            conn.sendall(data)
            conn.close()
        s.close()

    t = threading.Thread(target=server_loop, daemon=True)
    t.start()
    return host, port, t


def client_send_after_delay(host, port, msg, delay):
    time.sleep(delay)
    with socket.create_connection((host, port)) as c:
        t0 = time.perf_counter()
        c.sendall(msg.encode())
        resp = c.recv(1024)
        dt = (time.perf_counter() - t0) * 1000
        print(f"[client] 往返耗时约 {dt:.1f} ms, 收到: {resp.decode()}")


if __name__ == "__main__":
    host, port, t = blocking_server_once()
    # 第一个客户端立即发送；第二个稍后发送，观察其等待前一个处理完成
    c1 = threading.Thread(target=client_send_after_delay, args=(host, port, "hello-1", 0.0))
    c2 = threading.Thread(target=client_send_after_delay, args=(host, port, "hello-2", 0.05))
    c1.start(); c2.start()
    c1.join(); c2.join()
    t.join(timeout=2.0)
    print("观察：第二个连接在服务器处理第一个连接期间处于等待状态（阻塞串行）。")
