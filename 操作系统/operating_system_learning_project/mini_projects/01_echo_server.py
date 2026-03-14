"""
文件名: 01_echo_server.py
主题: 简单 Echo Server（对比线程模型与事件循环模型）

学习目标:
1. 构建“一连接一线程”的简易 Echo Server，理解其扩展性问题
2. 用短暂自测客户端验证并发处理能力与资源开销
3. 为后续与 asyncio 事件循环版本进行对比（参见 io_models/04_asyncio_intro.py）

工程要点:
- 每个连接创建一个线程，易于理解与实现
- 缺点：线程栈与上下文切换成本随连接数线性增长，不利于高并发
"""

import socket
import threading
import time


def handle_conn(conn, addr):
    try:
        data = conn.recv(1024)
        conn.sendall(data)
    finally:
        conn.close()


def start_threaded_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    s.listen(100)
    host, port = s.getsockname()
    print(f"[server] 线程版 Echo 启动在 {host}:{port}")

    # 后台线程：接收少量连接后退出，便于示例脚本结束
    stop_after = 5

    def accept_loop():
        nonlocal stop_after
        while stop_after > 0:
            conn, addr = s.accept()
            t = threading.Thread(target=handle_conn, args=(conn, addr), daemon=True)
            t.start()
            stop_after -= 1
        s.close()

    t = threading.Thread(target=accept_loop, daemon=True)
    t.start()
    return host, port, t


def run_clients(host, port):
    for i in range(5):
        with socket.create_connection((host, port)) as c:
            msg = f"hello-{i}".encode()
            c.sendall(msg)
            resp = c.recv(1024)
            print(f"[client-{i}] 收到回显: {resp.decode()}")


if __name__ == "__main__":
    host, port, t = start_threaded_server()
    # 等待服务端 ready
    time.sleep(0.1)
    run_clients(host, port)
    # 等待服务端线程结束
    t.join(timeout=2.0)
    print("[server] 线程版已退出；思考与 asyncio 版本的差异与扩展性。")
