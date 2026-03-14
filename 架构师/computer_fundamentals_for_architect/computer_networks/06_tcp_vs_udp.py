"""
文件名: 06_tcp_vs_udp.py
主题: TCP vs UDP（连接、可靠性、顺序、拥塞控制、应用场景）

本文件用真实 socket 做两组对照：
- UDP：sendto/recvfrom 一次对应一个 datagram（保留消息边界，但可能丢/乱序/重复）
- TCP：sendall/recv 面向字节流（不保留消息边界，需要应用协议做 framing）

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import socket
import threading
import time


HOST = "127.0.0.1"
TCP_PORT = 25011
UDP_PORT = 25012


def tcp_echo_server(ready: threading.Event) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        # 概念：SOCK_STREAM（TCP） vs SOCK_DGRAM（UDP）
        # 定义：SOCK_STREAM 表示面向连接的字节流（TCP）；SOCK_DGRAM 表示无连接的 datagram（UDP）。
        # 作用：这里创建 TCP server 的监听 socket，后续通过 listen/accept 建立连接并在连接上收发字节流。
        # 关联：TCP 需要握手与状态机；UDP 不需要连接但可靠性通常由上层协议补齐（如 QUIC）。
        # 数据流：创建 TCP socket -> bind/listen -> accept 产出连接 socket -> recv 从内核缓冲读字节 -> sendall 回写字节流。
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, TCP_PORT))
        s.listen(8)
        ready.set()
        conn, _ = s.accept()
        # 概念：accept（连接建立后的端点）
        # 定义：accept 从监听队列取出一个已完成握手的连接，并返回连接 socket。
        # 作用：后续对 conn 的 recv/sendall 都在这条连接上发生。
        # 关联：连接数与线程模型/IO 多路复用强相关；短连接高峰会导致队列与 TIME_WAIT 问题。
        # 数据流：客户端 connect 握手完成 -> 入队 -> accept 取出 -> conn 建立 -> 数据进入 conn.recv 缓冲。
        with conn:
            # 故意把接收数据“拼接后再回”，制造粘包/拆包的直觉
            buf = b""
            while True:
                data = conn.recv(8)
                # 概念：Message Boundary（消息边界）缺失
                # 定义：TCP 只有字节流，recv(8) 只是“最多读 8 字节”，并不对应一次 sendall 的边界。
                # 作用：这里故意用小 buffer 多次 recv，把数据拼接到 buf，让你观察到“拆包/粘包”的可能形态。
                # 关联：与应用层 framing（长度前缀/分隔符/固定长度）直接相关；HTTP/1.1 的 header/body 边界就是一种 framing。
                # 数据流：对端 sendall 两次 -> 内核可能合并/拆分成多个 segment -> 本端 recv 逐次读出 -> 拼接到 buf -> 达到阈值后回包。
                if not data:
                    break
                buf += data
                if len(buf) >= 10:
                    conn.sendall(b"tcp_echo:" + buf)
                    buf = b""


def udp_echo_server(ready: threading.Event) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        # 概念：Datagram（报文）与消息边界
        # 定义：UDP 传输单位是 datagram；一次 sendto 产生一个 datagram，一次 recvfrom 对应读取一个 datagram（可能丢）。
        # 作用：这里创建 UDP server，通过 recvfrom 收到 datagram 并原样回写。
        # 关联：UDP 不保证可靠性与顺序；如果应用要“可靠消息”，需要自己做序列号/ACK/重传/拥塞控制等。
        # 数据流：客户端 sendto -> 网络传输 datagram -> 服务器 recvfrom 取出 (data, addr) -> sendto 回写到 addr。
        s.bind((HOST, UDP_PORT))
        ready.set()
        for _ in range(3):
            data, addr = s.recvfrom(4096)
            # 概念：recvfrom 返回 addr（对端地址）
            # 定义：UDP 无连接，服务端每次收包都会得到对端地址 addr，用于回包路由。
            # 作用：这里用 addr 作为 sendto 的目的地址，实现 echo。
            # 关联：与 NAT 映射有关：公网侧看到的 addr 可能是 NAT 的地址/端口，而非真实内网客户端地址。
            # 数据流：内核把 datagram 与源地址一起交付 -> recvfrom 返回 -> 应用决定回包目标 -> sendto 发回。
            # UDP 保留消息边界：一次 recvfrom 对应一次 sendto 的 datagram（可能丢）
            s.sendto(b"udp_echo:" + data, addr)


def demo_tcp_stream() -> None:
    print("\n=== TCP：字节流（粘包/拆包直觉） ===")
    with socket.create_connection((HOST, TCP_PORT), timeout=2) as c:
        # 连续发送两段，接收端可能一次 recv 收到半段或多段组合
        c.sendall(b"hello")
        c.sendall(b"world")
        # 由于 server 的逻辑是累计到 10 字节才回，这里会一次收到 echo:helloworld
        data = c.recv(4096)
        print("recv:", data)
    print("解释：TCP 没有消息边界，应用层必须定义协议（长度前缀/分隔符/固定长度）。")


def demo_udp_datagram() -> None:
    print("\n=== UDP：保留消息边界（datagram） ===")
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as c:
        c.settimeout(2)
        for msg in [b"hello", b"world", b"bye"]:
            c.sendto(msg, (HOST, UDP_PORT))
            data, _ = c.recvfrom(4096)
            print("recv:", data)
    print("解释：UDP 一次 sendto 对应一次 datagram；但不保证到达、顺序与不重复。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 以为 UDP 更快就一定更好：UDP 的可靠性与拥塞控制需要你自己做，复杂度更高。")
    print("2) 把 TCP 当消息协议：TCP 是流，消息边界要靠应用协议。")
    print("3) 忽略 MTU：UDP 报文过大可能被 IP 分片，丢任意分片就丢整包，可靠性更差。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- TCP 提供可靠性与拥塞控制，适合通用业务；UDP 适合实时/自定义传输控制场景。")
    print("- 选型要看端到端目标：延迟、丢包容忍、带宽、连接数、实现复杂度。")
    print("- 面试常问：TCP/UDP 差异？为什么 TCP 会粘包？UDP 为什么可能丢包？")


def main() -> None:
    tcp_ready = threading.Event()
    udp_ready = threading.Event()
    # 概念：Threading + Ready Signal（并发启动与就绪信号）
    # 定义：就绪信号(ready signal)是并发程序里用来表示“服务端已 bind/listen 完成，可接受请求”的同步机制。
    # 作用：这里用 threading.Event 避免 client 早于 server 启动导致连接失败（ConnectionRefused）。
    # 关联：与真实系统的“服务发现/健康检查”概念类似：只有 ready 的实例才应接流量。
    # 数据流：启动 server 线程 -> server bind/listen/bind 完成后 ready.set() -> main 等待 ready -> 再发起 client 请求。
    threading.Thread(target=tcp_echo_server, args=(tcp_ready,), daemon=True).start()
    threading.Thread(target=udp_echo_server, args=(udp_ready,), daemon=True).start()
    tcp_ready.wait(timeout=1.0)
    udp_ready.wait(timeout=1.0)

    # 先跑 UDP（更快结束），再跑 TCP
    demo_udp_datagram()
    demo_tcp_stream()

    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
