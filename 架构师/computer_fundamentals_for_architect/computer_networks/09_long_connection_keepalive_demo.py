"""
文件名: 09_long_connection_keepalive_demo.py
主题: 长连接 vs 短连接 + KeepAlive（用 TCP/HTTP 思维解释架构影响）

本文件用真实 socket 做“单连接多次请求”的实验，帮助你形成工程直觉：
- 长连接的收益：减少握手与 TIME_WAIT，复用拥塞控制状态与连接资源
- 长连接的代价：需要 idle timeout、心跳/读写超时、连接池与回收，否则资源会被连接占满

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import socket
import threading
import time


HOST = "127.0.0.1"
PORT = 25031


def server(ready: threading.Event) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(8)
        ready.set()
        conn, addr = s.accept()
        with conn:
            conn.settimeout(3.0)
            # 概念：Idle Timeout（空闲超时）与长连接回收
            # 定义：空闲超时是指连接在一段时间无读写活动时被主动关闭，以回收 fd/缓冲等资源。
            # 作用：这里设置 3s 的 timeout，避免 client 不再发送请求时 server 线程永久阻塞在 recv 上。
            # 关联：与 keep-alive 的连接复用成对出现：复用会延长连接寿命，因此必须设置回收策略防止连接泄漏。
            # 数据流：连接建立 -> 进入 recv 等待 -> 超过 3s 无数据 -> socket.timeout -> server return -> conn 关闭释放资源。
            # 这里实现一个极简“按行请求”的协议：每行一个请求
            buf = b""
            while True:
                try:
                    chunk = conn.recv(4096)
                except socket.timeout:
                    return
                if not chunk:
                    return
                buf += chunk
                while b"\n" in buf:
                    line, _, buf = buf.partition(b"\n")
                    # 概念：Application Framing（应用层分帧/协议边界）
                    # 定义：在 TCP byte stream 上，应用必须定义消息边界；这里用换行符 '\\n' 作为消息分隔符。
                    # 作用：把累积缓冲 buf 切成一条条“请求行”，避免粘包/拆包导致一次 recv 得到半条或多条请求。
                    # 关联：与 HTTP/1.1 的 CRLFCRLF + Content-Length 属于同类问题；没有 framing 就无法正确解析多请求复用。
                    # 数据流：多次 recv 得到 chunk -> 追加到 buf -> partition 找到一行 -> 产出 line 作为一次请求 -> 保留余下 buf 等待下次数据拼接。
                    # 模拟服务端处理耗时
                    time.sleep(0.02)
                    conn.sendall(b"OK:" + line + b"\n")


def demo_long_connection() -> None:
    print("\n=== 长连接：复用同一 TCP 连接发送多次请求 ===")
    with socket.create_connection((HOST, PORT), timeout=2) as c:
        c.settimeout(2)
        # 概念：Keep-Alive（连接复用）的客户端形态
        # 定义：Keep-Alive 在客户端侧最直接的表现就是“复用同一个 socket 发送多次请求”，而不是每次 connect。
        # 作用：这里在同一个 c 上循环 sendall/recv，模拟连接池复用下游连接的行为。
        # 关联：与连接池 max size、下游容量、负载均衡黏连效应相关；也与超时/心跳一起决定连接存活与故障检测速度。
        # 数据流：create_connection 建立 TCP -> for 循环写入请求行 -> server 回包 -> client 读取到 '\\n' 边界 -> 打印 RTT -> 连接保持到退出 with 自动关闭。
        for i in range(5):
            msg = f"req{i}".encode("utf-8")
            start = time.perf_counter()
            c.sendall(msg + b"\n")
            resp = b""
            while not resp.endswith(b"\n"):
                resp += c.recv(4096)
            cost = time.perf_counter() - start
            print(f"{msg!r} -> {resp.strip()!r}, rtt~={cost:.6f}s")

    print("解释：请求走同一连接，避免反复 connect/握手；但连接需要维护与回收。")


def short_connection_client_roundtrip() -> float:
    # 每次请求都新建连接（短连接）
    start = time.perf_counter()
    with socket.create_connection((HOST, PORT), timeout=2) as c:
        c.settimeout(2)
        c.sendall(b"once\n")
        resp = b""
        while not resp.endswith(b"\n"):
            resp += c.recv(4096)
    return time.perf_counter() - start


def demo_short_connection_cost() -> None:
    print("\n=== 短连接：每次请求都新建连接（概念说明） ===")
    print("本文件的 server 只 accept 一次连接，无法直接跑多次短连接。")
    print("但是你可以从成本模型理解：短连接要反复握手/分配资源/TIME_WAIT，峰值时容易出问题。")
    print("工程实践：除非业务确实低频或需要强隔离，否则通常使用连接池/KeepAlive。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 长连接=永不关闭：需要 idle timeout，否则会积累僵尸连接与资源泄漏。")
    print("2) 只配连接池大小不看下游容量：连接池过大可能把下游打爆。")
    print("3) 忽略半开连接：网络中断时一端可能不知情，需要心跳/读写超时检测。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 长连接的收益来自减少握手与连接抖动；代价是连接管理与故障检测复杂度。")
    print("- KeepAlive/连接池是高并发系统的基础设施；同时要配合超时、心跳、限流与隔离。")
    print("- 面试常问：长连接与短连接差异？TIME_WAIT 是什么？连接池为什么能提升吞吐？")


def main() -> None:
    ready = threading.Event()
    threading.Thread(target=server, args=(ready,), daemon=True).start()
    ready.wait(timeout=1.0)
    demo_long_connection()
    demo_short_connection_cost()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
