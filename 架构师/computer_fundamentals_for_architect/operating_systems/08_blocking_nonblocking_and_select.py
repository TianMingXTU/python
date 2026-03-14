"""
文件名: 08_blocking_nonblocking_and_select.py
主题: IO 模型：阻塞 IO / 非阻塞 IO / IO 多路复用（select 的演示）

本文件用 echo server + selectors 对比阻塞 IO 与多路复用在连接上的表现差异。
注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import selectors
import socket
import threading
import time


def start_echo_server(port: int, ready: threading.Event) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("127.0.0.1", port))
        s.listen()
        ready.set()
        conn, _ = s.accept()
        with conn:
            # 故意延迟回包，模拟“服务端处理/网络等待”
            while True:
                data = conn.recv(4096)
                if not data:
                    break
                time.sleep(0.05)
                conn.sendall(b"echo:" + data)
                # 概念：Blocking Accept/Recv（阻塞接收）
                # 定义：没有数据时 recv 挂起线程直到数据到达或连接关闭。
                # 作用：简单易用，但连接数大时需要大量线程与切换，难以扩展。
                # 关联：非阻塞 + 多路复用能用少量线程管理大量连接。
                # 数据流：内核维护套接字缓冲 -> 数据到达触发就绪 -> accept/recv 把数据从内核缓冲搬到用户态。


def demo_blocking_io(port: int) -> None:
    print("\n=== 阻塞 IO：recv 会阻塞线程 ===")
    with socket.create_connection(("127.0.0.1", port), timeout=2) as c:
        c.sendall(b"hello")
        start = time.perf_counter()
        data = c.recv(4096)  # 阻塞等待服务端回包
        cost = time.perf_counter() - start
        print(f"blocking recv cost={cost:.6f}s, data={data!r}")

    print("解释：阻塞 IO 把线程挂起在内核里，线程数量增多会带来调度与内存开销。")


def demo_nonblocking_with_select(port: int) -> None:
    print("\n=== IO 多路复用：用 selectors 等待就绪事件 ===")
    sel = selectors.DefaultSelector()

    c = socket.create_connection(("127.0.0.1", port), timeout=2)
    c.setblocking(False)
    sel.register(c, selectors.EVENT_READ | selectors.EVENT_WRITE)

    send_buf = b"hello"
    recv_buf = b""
    start = time.perf_counter()

    while True:
        events = sel.select(timeout=1.0)
        # 概念：I/O Multiplexing（IO 多路复用）
        # 定义：在单线程里等待多个 fd 的就绪事件，避免为每个连接创建一个阻塞线程。
        # 作用：selectors 把“等待就绪”与“读写处理”分离，降低线程数与切换成本。
        # 关联：select/poll/epoll/kqueue 等后端差异体现在就绪列表构建与内核开销上。
        # 数据流：调用 select -> 内核判断哪些 fd 可读/可写 -> 返回事件列表 -> 用户态按事件执行 send/recv。
        if not events:
            raise TimeoutError("selector 等待超时")
        for key, mask in events:
            sock: socket.socket = key.fileobj  # type: ignore[assignment]
            if mask & selectors.EVENT_WRITE and send_buf:
                try:
                    sent = sock.send(send_buf)
                    send_buf = send_buf[sent:]
                except BlockingIOError:
                    pass
            if mask & selectors.EVENT_READ:
                try:
                    chunk = sock.recv(4096)
                except BlockingIOError:
                    chunk = b""
                if chunk:
                    recv_buf += chunk
                if recv_buf.startswith(b"echo:hello"):
                    cost = time.perf_counter() - start
                    print(f"select recv cost={cost:.6f}s, data={recv_buf!r}")
                    sel.unregister(sock)
                    sock.close()
                    return


def demo_select_concept_difference() -> None:
    print("\n=== select/poll/epoll 概念差异（要点） ===")
    print("select：传入 fd 集合，每次等待都要把集合从用户态拷到内核，内核通常线性扫描。")
    print("poll：接口更现代，去掉了 select 的部分限制，但仍倾向线性扫描。")
    print("epoll（Linux）：把关注的 fd 注册到内核，事件就绪时把就绪列表返回，适合大量连接。")
    print("提醒：这三者是‘就绪通知机制’，真正的吞吐还取决于应用处理能力与反压策略。")


def main() -> None:
    port = 23456
    ready = threading.Event()
    server = threading.Thread(target=start_echo_server, args=(port, ready), daemon=True)
    server.start()
    ready.wait(timeout=1.0)

    demo_blocking_io(port)

    # 重启一个 server 给 select 演示用（避免复用同一个连接）
    ready2 = threading.Event()
    server2 = threading.Thread(target=start_echo_server, args=(port + 1, ready2), daemon=True)
    server2.start()
    ready2.wait(timeout=1.0)
    demo_nonblocking_with_select(port + 1)

    demo_select_concept_difference()


if __name__ == "__main__":
    main()
