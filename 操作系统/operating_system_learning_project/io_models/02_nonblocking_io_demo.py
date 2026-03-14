"""
文件名: 02_nonblocking_io_demo.py
主题: 非阻塞 I/O 与忙轮询的代价

学习目标:
1. 将套接字置为非阻塞，理解立即返回与 EWOULDBLOCK
2. 观察忙轮询的 CPU 浪费，讨论为何需要多路复用
3. 为 select/asyncio 做铺垫

核心概念:
- 非阻塞: 系统调用立即返回，数据未就绪时返回错误码（或抛出异常）
- 忙轮询: 反复尝试读取/写入，浪费 CPU；工程上需配合 select/epoll

注意:
- 教学演示：本例故意使用忙轮询，引出 select 的必要性
"""

import socket
import time


def server(host="127.0.0.1", port=0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((host, port))
    s.listen(1)
    return s, s.getsockname()


def nonblocking_client(addr):
    c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    c.setblocking(False)
    try:
        c.connect(addr)
    except BlockingIOError:
        # 连接建立中（非阻塞）
        pass
    # 忙轮询等待连接建立与可写
    t0 = time.perf_counter()
    while True:
        try:
            c.send(b"hi\n")
            break
        except (BlockingIOError, OSError):
            # 未就绪，短暂休眠避免 100% 占用（但仍低效）
            time.sleep(0.005)
    # 读回显
    buf = b""
    while not buf.endswith(b"\n"):
        try:
            chunk = c.recv(1024)
            if not chunk:
                break
            buf += chunk
        except BlockingIOError:
            time.sleep(0.005)
    dt = (time.perf_counter() - t0) * 1000
    c.close()
    print(f"[client] 忙轮询往返耗时约 {dt:.1f} ms, 收到: {buf.decode().strip()}")


def blocking_accept_echo(s):
    conn, _ = s.accept()
    data = conn.recv(1024)
    conn.sendall(data)
    conn.close()


if __name__ == "__main__":
    s, addr = server()
    print(f"[server] 监听 {addr[0]}:{addr[1]}")
    # 并行不易，此处演示顺序：先发起非阻塞连接与忙轮询，再由服务器端阻塞 accept 处理
    # 在真实系统中应使用 select/asyncio 避免忙轮询。
    nonblocking_client(addr)
    blocking_accept_echo(s)
    s.close()
    print("结论：非阻塞配合忙轮询低效，应结合 select/epoll 进行事件驱动。")
