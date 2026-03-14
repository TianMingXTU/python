"""
文件名: 03_select_demo.py
主题: 基于 select 的多路复用（跨平台可运行）

学习目标:
1. 使用 select 同时处理多个客户端连接
2. 对比阻塞/忙轮询：事件驱动避免无效等待与 CPU 浪费
3. 认识 select 的局限：fd 集合大小限制、拷贝开销；引出 poll/epoll
"""

import socket
import select
import threading


def select_echo_server():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0))
    srv.listen(100)
    host, port = srv.getsockname()
    print(f"[server] select 回显监听 {host}:{port}")

    # 就绪集合
    inputs = [srv]
    outputs = []
    buffers = {}
    stop_after = 5  # 只处理 5 个请求后退出

    def loop():
        nonlocal stop_after
        while inputs and stop_after > 0:
            readable, writable, _ = select.select(inputs, outputs, [], 0.5)
            for s in readable:
                if s is srv:
                    conn, addr = srv.accept()
                    conn.setblocking(False)
                    inputs.append(conn)
                    buffers[conn] = b""
                else:
                    data = s.recv(1024)
                    if data:
                        buffers[s] += data
                        if s not in outputs:
                            outputs.append(s)
                    else:
                        if s in outputs:
                            outputs.remove(s)
                        inputs.remove(s)
                        s.close()
            for s in writable:
                if buffers.get(s):
                    s.send(buffers[s])
                    buffers[s] = b""
                    if s in outputs:
                        outputs.remove(s)
                    inputs.remove(s)
                    s.close()
                    stop_after -= 1
        srv.close()

    t = threading.Thread(target=loop, daemon=True)
    t.start()
    return host, port, t


def client(host, port, i):
    with socket.create_connection((host, port)) as c:
        msg = f"hello-{i}\n".encode()
        c.sendall(msg)
        resp = c.recv(1024)
        print(f"[client-{i}] 收到: {resp.decode().strip()}")


if __name__ == "__main__":
    host, port, t = select_echo_server()
    cs = [threading.Thread(target=client, args=(host, port, i)) for i in range(5)]
    for th in cs: th.start()
    for th in cs: th.join()
    t.join(timeout=2.0)
    print("结论：select 同时管理多个连接的就绪事件，避免了阻塞与忙轮询。")
