"""
文件名: 04_tcp_handshake_teardown_sim.py
主题: TCP 连接建立与释放：三次握手、四次挥手（概念模拟）

本文件用“概念模拟”把 TCP state machine（状态机）与 segment（报文段）在握手/挥手中的流转顺序写成可运行代码。
关键概念会在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class TcpState(Enum):
    # 概念：TCP State Machine（TCP 状态机）
    # 定义：TCP 状态机是连接端点在不同阶段（建立、传输、关闭）所处状态的集合及其迁移规则。
    # 作用：本枚举为 TcpEndpoint.state 提供取值范围，确保握手/挥手迁移在代码里可读、可追踪。
    # 关联：与三次握手(SYN/SYN-ACK/ACK)、四次挥手(FIN/ACK)是一体的；TIME_WAIT 是状态机里专门处理“连接重用与旧报文过期”的状态。
    # 数据流：事件到来（收到 Segment 或本端调用 close/connect）-> on_receive/close_* 根据当前 state 选择迁移 -> 产生 reply Segment 或结束。
    CLOSED = auto()
    LISTEN = auto()
    SYN_SENT = auto()
    SYN_RECEIVED = auto()
    ESTABLISHED = auto()
    FIN_WAIT_1 = auto()
    FIN_WAIT_2 = auto()
    CLOSE_WAIT = auto()
    LAST_ACK = auto()
    TIME_WAIT = auto()


@dataclass(frozen=True)
class Segment:
    # 概念：TCP Segment（报文段）中的 flag/seq/ack
    # 定义：Segment 是 TCP 传输单位的抽象；flag（SYN/ACK/FIN）表达控制意图，seq/ack 表达“可靠有序字节流”的位置确认。
    # 作用：本示例用 Segment 作为端点之间交换的消息对象，驱动握手/挥手状态迁移。
    # 关联：seq/ack 的语义与可靠传输（重传/滑动窗口）相关；SYN/FIN 是连接建立/释放的控制段。
    # 数据流：本端构造 Segment -> exchange 打印并交给对端 on_receive -> 对端解析 flag/seq/ack -> 返回 reply Segment（可能递归继续）。
    syn: bool = False
    ack: bool = False
    fin: bool = False
    seq: int = 0
    ack_num: int = 0

    def flags(self) -> str:
        f = []
        if self.syn:
            f.append("SYN")
        if self.ack:
            f.append("ACK")
        if self.fin:
            f.append("FIN")
        return "|".join(f) if f else "NONE"


class TcpEndpoint:
    def __init__(self, name: str) -> None:
        self.name = name
        self.state = TcpState.CLOSED
        # 概念：ISN (Initial Sequence Number) 与 seq
        # 定义：ISN 是连接建立时双方各自选择的初始 seq；seq 表示“本端下一个要发送的字节序号”（控制段也会消耗序号）。
        # 作用：本示例用 isn/seq 让握手中的 ack_num=peer_seq+1 有清晰来源，并让挥手中的 FIN 也遵循“消耗一个序号”的规则。
        # 关联：与旧连接报文污染（旧 segment 被误认为新连接数据）相关；真实 TCP 会随机化 ISN 增强安全性与避免冲突。
        # 数据流：初始化 isn/seq -> connect/close_active 构造 segment 使用当前 seq -> 发送后 seq += 1 -> 对端用 ack_num 确认该序号。
        self.isn = 100  # 教学固定 ISN，真实实现会随机化
        self.seq = self.isn
        self.peer_isn = None

    def listen(self) -> None:
        self.state = TcpState.LISTEN
        # 概念：LISTEN（被动打开）
        # 定义：LISTEN 是服务端端点的被动打开状态，表示“等待对端发起连接（SYN）”。
        # 作用：本示例用 listen() 显式把 server 放到 LISTEN，让后续 on_receive 能接受 SYN 并进入 SYN_RECEIVED。
        # 关联：与真实 socket listen(backlog) 的语义相呼应；LISTEN 是握手状态机的入口之一。
        # 数据流：server.listen() -> server.state=LISTEN -> 收到 client 的 SYN segment -> on_receive 走 LISTEN 分支产生 SYN+ACK。

    def connect(self) -> Segment:
        self.state = TcpState.SYN_SENT
        seg = Segment(syn=True, seq=self.seq)
        # 概念：SYN（同步段）与 SYN_SENT
        # 定义：SYN 是发起连接建立的控制段；SYN_SENT 表示“已发送 SYN，等待对端的 SYN+ACK”。
        # 作用：这里构造 SYN segment 作为握手第一步的输出，并把本端状态迁移到 SYN_SENT。
        # 关联：与服务端 LISTEN/SYN_RECEIVED 相配合；SYN 会消耗一个序号，因此发送后 seq 需要 +1。
        # 数据流：client.connect() -> state=SYN_SENT -> 输出 Segment(SYN, seq=client.seq) -> exchange 发送到 server.on_receive -> 驱动后续回复。
        self.seq += 1
        return seg

    def on_receive(self, seg: Segment) -> Segment | None:
        # 极简状态机：只处理握手/挥手关键事件
        if self.state == TcpState.LISTEN and seg.syn and not seg.ack:
            self.state = TcpState.SYN_RECEIVED
            self.peer_isn = seg.seq
            reply = Segment(syn=True, ack=True, seq=self.seq, ack_num=seg.seq + 1)
            # 概念：SYN_RECEIVED 与 SYN+ACK
            # 定义：SYN_RECEIVED 表示“已收到对端 SYN，并发送了 SYN+ACK，等待对端最终 ACK”。
            # 作用：服务端记录 peer_isn，并用 ack_num=peer_seq+1 告诉客户端：你的 SYN 序号已确认。
            # 关联：ack_num 语义与可靠传输一致：确认的是“下一个期望的序号”；这也是为什么旧 seq 会污染新连接。
            # 数据流：server 收到 client SYN -> state=SYNC_RECEIVED -> 构造 SYN+ACK(reply) -> exchange 发送回 client -> client 进入 ESTABLISHED 并回 ACK。
            self.seq += 1
            return reply

        if self.state == TcpState.SYN_SENT and seg.syn and seg.ack:
            self.state = TcpState.ESTABLISHED
            self.peer_isn = seg.seq
            # 概念：ESTABLISHED（连接已建立）
            # 定义：ESTABLISHED 表示双方已确认连接建立，可以进行可靠字节流传输。
            # 作用：客户端收到 SYN+ACK 后进入 ESTABLISHED，并发送最后一个 ACK 完成三次握手。
            # 关联：三次握手的最后 ACK 让服务端确认“客户端也收到了服务端的 SYN”；否则服务端可能一直重传 SYN+ACK。
            # 数据流：client 收到 server SYN+ACK -> state=ESTABLISHED -> 构造 ACK(ack_num=server_seq+1) -> 发回 server -> server 收到 ACK 后也进入 ESTABLISHED。
            reply = Segment(ack=True, seq=self.seq, ack_num=seg.seq + 1)
            return reply

        if self.state == TcpState.SYN_RECEIVED and seg.ack:
            self.state = TcpState.ESTABLISHED
            return None

        # 挥手：主动关闭方
        if self.state == TcpState.ESTABLISHED and seg.fin:
            # 收到对方 FIN：我进入 CLOSE_WAIT，先 ACK；稍后我也会发 FIN
            self.state = TcpState.CLOSE_WAIT
            # 概念：FIN 与 CLOSE_WAIT（被动关闭）
            # 定义：FIN 表示“发送方向不再有数据”；CLOSE_WAIT 表示“已收到对端 FIN，等待本端应用关闭发送方向”。
            # 作用：被动关闭方必须先 ACK 对端 FIN，保证对端能结束发送方向；本端可能还要把剩余业务数据发完再发自己的 FIN。
            # 关联：这解释了为什么挥手通常是四次：ACK 与 FIN 可能分离（全双工两个方向独立关闭）。
            # 数据流：对端发送 FIN -> 本端 on_receive 收到 -> state= CLOSE_WAIT -> 回 ACK -> 之后应用决定何时 close_passive_send_fin 发 FIN。
            reply = Segment(ack=True, seq=self.seq, ack_num=seg.seq + 1)
            return reply

        if self.state == TcpState.FIN_WAIT_1 and seg.ack:
            self.state = TcpState.FIN_WAIT_2
            return None

        if self.state == TcpState.FIN_WAIT_2 and seg.fin:
            self.state = TcpState.TIME_WAIT
            # 概念：TIME_WAIT（主动关闭方等待）
            # 定义：TIME_WAIT 是主动关闭方在发送最终 ACK 后等待 2*MSL 的状态，用于确保对端收到 ACK，并让旧报文在网络中过期。
            # 作用：这里把主动关闭方从 FIN_WAIT_2 迁移到 TIME_WAIT，体现“连接释放也需要可靠性保证”。
            # 关联：与短连接高 QPS 下的端口耗尽、TIME_WAIT 堆积直接相关；连接池/Keep-Alive 能显著降低进入 TIME_WAIT 的频率。
            # 数据流：主动关闭方发 FIN -> 收到 ACK 进入 FIN_WAIT_2 -> 再收到对端 FIN -> 回最终 ACK 并进入 TIME_WAIT -> 等待后进入 CLOSED（本示例省略定时器）。
            reply = Segment(ack=True, seq=self.seq, ack_num=seg.seq + 1)
            return reply

        if self.state == TcpState.LAST_ACK and seg.ack:
            self.state = TcpState.CLOSED
            return None

        return None

    def close_active(self) -> Segment:
        # 主动关闭：发 FIN
        if self.state != TcpState.ESTABLISHED:
            raise RuntimeError("只有 ESTABLISHED 才能主动 close")
        self.state = TcpState.FIN_WAIT_1
        seg = Segment(fin=True, seq=self.seq)
        self.seq += 1
        return seg

    def close_passive_send_fin(self) -> Segment:
        # 被动关闭方在 CLOSE_WAIT 状态下发送 FIN
        if self.state != TcpState.CLOSE_WAIT:
            raise RuntimeError("只有 CLOSE_WAIT 才能发送 FIN（模拟）")
        self.state = TcpState.LAST_ACK
        seg = Segment(fin=True, seq=self.seq)
        self.seq += 1
        return seg


def exchange(a: TcpEndpoint, b: TcpEndpoint, seg: Segment) -> None:
    print(f"{a.name:>6} -> {b.name:<6}: {seg.flags():<8} seq={seg.seq} ack={seg.ack_num}")
    reply = b.on_receive(seg)
    if reply is not None:
        exchange(b, a, reply)
    # 概念：Event-driven Exchange（事件驱动交互）
    # 定义：事件驱动指“收到一个事件（segment）就触发一次状态机处理并产生可能的下一事件（reply）”。
    # 作用：用递归把握手/挥手中“你来我往”的 segment 序列串起来，学习者能一眼看到顺序与状态变化。
    # 关联：与真实网络中的收包中断/协议栈处理/应用回调类似；本文件把异步网络事件简化成同步递归调用。
    # 数据流：exchange(a->b, seg) -> b.on_receive(seg) 迁移状态 -> 生成 reply -> exchange(b->a, reply) 继续，直到无 reply 停止。


def demo_three_way_handshake() -> None:
    print("\n=== 三次握手（概念模拟） ===")
    client = TcpEndpoint("client")
    server = TcpEndpoint("server")
    server.listen()

    syn = client.connect()
    exchange(client, server, syn)

    print("client state:", client.state)
    print("server state:", server.state)
    print("解释：三次握手让双方确认双向可达，并协商初始序列号，避免旧报文污染新连接。")


def demo_four_way_teardown() -> None:
    print("\n=== 四次挥手（概念模拟） ===")
    client = TcpEndpoint("client")
    server = TcpEndpoint("server")
    server.listen()
    exchange(client, server, client.connect())

    fin = client.close_active()
    exchange(client, server, fin)

    # 服务端此时在 CLOSE_WAIT，模拟它把剩余数据发完后也关闭
    fin2 = server.close_passive_send_fin()
    exchange(server, client, fin2)

    print("client state:", client.state)
    print("server state:", server.state)
    print("解释：四次挥手体现 TCP 的全双工：两个方向分别关闭。TIME_WAIT 保护连接重用与报文过期。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 把 TCP 当消息协议：TCP 是字节流，需要应用层定义消息边界。")
    print("2) 忽略 TIME_WAIT：短连接高峰会堆积 TIME_WAIT，导致端口耗尽与连接失败。")
    print("3) 没有超时：网络调用没有超时会导致线程/协程永久挂起，最终资源耗尽。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 三次握手/四次挥手决定了连接成本与状态管理：连接池/Keep-Alive 的价值来自这里。")
    print("- TIME_WAIT 与端口资源是容量规划的重要部分：高 QPS 短连接非常危险。")
    print("- 面试常问：为什么是三次？为什么挥手是四次？TIME_WAIT 为什么存在？")


def main() -> None:
    demo_three_way_handshake()
    demo_four_way_teardown()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
