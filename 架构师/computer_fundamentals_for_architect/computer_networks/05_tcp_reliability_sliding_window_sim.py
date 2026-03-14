"""
文件名: 05_tcp_reliability_sliding_window_sim.py
主题: TCP 可靠传输（序列号/ACK/重传）+ 滑动窗口/流量控制（概念模拟）

本文件把 TCP reliability（seq/ack/retransmission）与 sliding window（rwnd/cwnd）缩成可运行模型：
- 发送端按 mss 把 data 切分为多个 Segment，并允许在窗口内并发发送（in-flight）
- 接收端做 cumulative ACK（累积确认），用 expected 指针表达“我下一个想要的 seq”
- 网络层用 loss_rate 模拟丢包；发送端用 rto_ticks 模拟超时重传

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Segment:
    seq: int
    payload: bytes
    # 概念：Sequence Number (seq)（序列号）与 MSS 分段
    # 定义：seq 表示该 segment 对应的字节流起始偏移；MSS(Maximum Segment Size) 决定每段 payload 的最大大小。
    # 作用：发送端用 seq 给 payload 定位，接收端据此重组/判断是否按序到达。
    # 关联：与 ACK 的 ack_num 语义绑定（ack_num 表示“下一个期望的 seq”）；与滑动窗口一起决定并发在途数据量。
    # 数据流：Sender.make_segment 选择 [next_seq:next_seq+size] -> 赋给 Segment.payload 并设置 Segment.seq=next_seq -> 交给 Network.deliver/Receiver.on_segment。


@dataclass(frozen=True)
class Ack:
    ack_num: int
    # 概念：Cumulative ACK（累积确认）
    # 定义：ack_num 表示“我已经连续收到 [0, ack_num) 的所有字节，下一个期望的是 ack_num 对应的字节”。
    # 作用：接收端用 ack_num 驱动发送端滑动窗口前进（base 更新），从而允许继续发送新数据。
    # 关联：与重传判断（超时未被 ack 覆盖的 seq 需要重传）相关；与 out-of-order 缓存共同决定 ack 变化节奏。
    # 数据流：Receiver.on_segment 更新 expected -> 构造 Ack(ack_num=expected) -> Sender.on_ack 移除 inflight 并更新 base。


@dataclass
class SimStats:
    sent: int = 0
    retransmitted: int = 0
    dropped: int = 0
    acks: int = 0


class Network:
    def __init__(self, loss_rate: float) -> None:
        self.loss_rate = loss_rate

    def deliver(self, seg: Segment) -> Segment | None:
        # 概念模拟：丢包
        if random.random() < self.loss_rate:
            return None
        return seg
        # 概念：Packet Loss（丢包）
        # 定义：丢包是指发送端发出的 segment 在网络中未能到达接收端（可能因拥塞丢弃、链路错误、队列溢出等）。
        # 作用：当 deliver 返回 None 时，接收端不会产生 ACK，发送端只能依赖超时重传来恢复可靠性。
        # 关联：丢包会触发重传与等待，放大 tail latency；应用层不当重试会与传输层重传叠加，形成流量放大。
        # 数据流：Sender 生成 seg -> Network.deliver 决定是否丢弃 -> 丢弃则无后续 Receiver.on_segment/ACK -> Sender.inflight 长时间不被确认 -> timeout_retransmissions 触发重发。


class Receiver:
    def __init__(self, rwnd: int) -> None:
        self.rwnd = rwnd
        self.expected = 0
        self.buffer: dict[int, bytes] = {}
        # 概念：Receive Window (rwnd) 与 Reassembly Buffer（重组缓存）
        # 定义：rwnd 是接收端通告的流量控制窗口，表示接收端还能接收的字节量；重组缓存用于临时保存乱序到达的数据段。
        # 作用：本示例用 expected + buffer 模拟“按序交付”：只有当 expected 对应的数据到齐才前进。
        # 关联：rwnd 与发送端可发送窗口共同决定有效窗口；expected/缓存体现了 seq 的意义（可以乱序到达但仍可重组）。
        # 数据流：Receiver 收到 seg -> 若 seg.seq==expected 则推进 expected 并尝试连续消费 buffer -> 返回 Ack(expected) 让发送端前进。

    def on_segment(self, seg: Segment) -> Ack:
        # 只实现最简“按序累积确认”：
        # - 如果收到期望 seq，就推进 expected
        # - 否则缓存，ACK 仍返回 expected（提示发送方我还缺前面的）
        if seg.seq == self.expected:
            self.buffer[seg.seq] = seg.payload
            self.expected += len(seg.payload)
            # 尝试消费后续连续的缓存
            while self.expected in self.buffer:
                self.expected += len(self.buffer[self.expected])
        else:
            self.buffer[seg.seq] = seg.payload
        return Ack(ack_num=self.expected)


class Sender:
    def __init__(self, data: bytes, mss: int, rwnd: int, cwnd: int, rto_ticks: int) -> None:
        self.data = data
        self.mss = mss
        self.base = 0  # 最早未确认的 seq
        self.next_seq = 0
        self.rwnd = rwnd
        self.cwnd = cwnd
        self.rto_ticks = rto_ticks
        self.inflight: dict[int, int] = {}  # seq -> send_tick（用于超时重传）
        # 概念：Sliding Window（滑动窗口）关键指针：base / next_seq / inflight
        # 定义：base 是最早未确认的 seq；next_seq 是下一个要发送的新数据 seq；inflight 记录已发送但未被 ACK 覆盖的数据段。
        # 作用：这三者共同决定当前窗口内已占用字节量(in-flight bytes)与还能继续发送的空间。
        # 关联：有效窗口 = min(rwnd, cwnd)；rwnd 做 flow control（接收端保护），cwnd 做 congestion control（网络保护）。
        # 数据流：make_segment 生成新段 -> inflight[seq]=tick -> 收到 ACK 后 on_ack 删除被覆盖的 inflight 并推进 base -> base 前进释放窗口空间。

    def can_send_bytes(self) -> int:
        # 有效窗口取 min(rwnd, cwnd)
        win = min(self.rwnd, self.cwnd)
        inflight_bytes = self.next_seq - self.base
        return max(0, win - inflight_bytes)
        # 概念：Effective Window（有效窗口）
        # 定义：有效窗口是发送端在当前时刻允许在途的最大字节量，受 rwnd 与 cwnd 双重约束。
        # 作用：返回还能继续发送多少字节，用来决定 make_segment 是否可以生成新数据段。
        # 关联：rwnd 体现接收端处理能力；cwnd 体现网络路径可承载能力；两者取 min 避免“接收端被打爆”或“网络被拥塞打爆”。
        # 数据流：当前 base/next_seq 计算 in-flight -> 与 win 比较 -> 得到剩余可发送空间 -> 驱动 make_segment 的 size 选择与发送节奏。

    def make_segment(self, tick: int) -> Segment | None:
        if self.next_seq >= len(self.data):
            return None
        if self.can_send_bytes() <= 0:
            return None
        size = min(self.mss, len(self.data) - self.next_seq, self.can_send_bytes())
        seg = Segment(seq=self.next_seq, payload=self.data[self.next_seq : self.next_seq + size])
        self.inflight[seg.seq] = tick
        self.next_seq += size
        return seg

    def on_ack(self, ack: Ack) -> None:
        if ack.ack_num <= self.base:
            return
        # 累积确认：ack_num 之前的都认为已收
        to_remove = [seq for seq in self.inflight.keys() if seq < ack.ack_num]
        for seq in to_remove:
            self.inflight.pop(seq, None)
        self.base = ack.ack_num

    def timeout_retransmissions(self, tick: int) -> list[Segment]:
        out: list[Segment] = []
        for seq, sent_tick in list(self.inflight.items()):
            if tick - sent_tick >= self.rto_ticks:
                # 超时重传：重新发送同一段
                payload = self.data[seq : min(seq + self.mss, len(self.data))]
                out.append(Segment(seq=seq, payload=payload))
                self.inflight[seq] = tick
        return out
        # 概念：RTO (Retransmission Timeout)（超时重传）
        # 定义：RTO 是发送端在未收到 ACK 的情况下等待的时间阈值；超过阈值认为 segment 可能丢失，需要重传以恢复可靠性。
        # 作用：扫描 inflight 中超过 rto_ticks 未确认的 seq，并重发对应 payload，保持“最终可达”。
        # 关联：RTO 设置过小会造成无谓重传与拥塞；过大会造成恢复慢、尾延迟高；应用层重试也必须与传输层重传协调。
        # 数据流：tick 递增 -> 对每个 inflight 计算 tick-sent_tick -> 超阈值则重建 Segment(seq,payload) -> 重新进入 Network.deliver/Receiver.on_segment/ACK 链路。


def simulate(loss_rate: float, rwnd: int, cwnd: int) -> SimStats:
    random.seed(7)
    payload = b"x" * 2000
    net = Network(loss_rate=loss_rate)
    recv = Receiver(rwnd=rwnd)
    send = Sender(data=payload, mss=200, rwnd=rwnd, cwnd=cwnd, rto_ticks=3)
    stats = SimStats()

    tick = 0
    while send.base < len(payload) and tick < 10_000:
        # 1) 先尝试发送新数据
        while True:
            seg = send.make_segment(tick)
            if seg is None:
                break
            stats.sent += 1
            delivered = net.deliver(seg)
            if delivered is None:
                stats.dropped += 1
            else:
                ack = recv.on_segment(delivered)
                stats.acks += 1
                send.on_ack(ack)

        # 2) 处理超时重传
        for seg in send.timeout_retransmissions(tick):
            stats.retransmitted += 1
            delivered = net.deliver(seg)
            if delivered is None:
                stats.dropped += 1
            else:
                ack = recv.on_segment(delivered)
                stats.acks += 1
                send.on_ack(ack)
        # 概念：Data Path（端到端数据路径）在模拟中的拆解
        # 定义：Data path 指从发送端产生数据到接收端确认（ACK）的整个链路；它决定吞吐、延迟与失败语义。
        # 作用：本循环把链路拆为两段：新发送链路（make_segment）与重传链路（timeout_retransmissions），便于观察丢包对系统的影响。
        # 关联：与真实系统中的“发送队列/网卡/内核缓冲/拥塞控制/接收缓存/ACK”是同一条逻辑链；应用层的 timeout/retry 是在此链路之上叠加。
        # 数据流：Sender 生成 seg -> Network.deliver(可能丢) -> Receiver.on_segment 更新 expected -> 产出 Ack -> Sender.on_ack 推进 base -> 窗口滑动允许继续发送；若丢包则 inflight 留存 -> RTO 触发重传再进入同一路径。

        tick += 1

    return stats


def demo_window_effect() -> None:
    print("\n=== 滑动窗口：窗口越大，吞吐潜力越大（概念模拟） ===")
    for cwnd in [200, 400, 800]:
        s = simulate(loss_rate=0.0, rwnd=800, cwnd=cwnd)
        print(f"loss=0, rwnd=800, cwnd={cwnd:<3} -> sent={s.sent}, retrans={s.retransmitted}, dropped={s.dropped}")
    print("解释：窗口越大，允许在途数据越多，RTT 固定时更容易填满带宽。")


def demo_loss_and_retransmit() -> None:
    print("\n=== 丢包与重传：尾延迟放大器（概念模拟） ===")
    for loss in [0.0, 0.01, 0.05]:
        s = simulate(loss_rate=loss, rwnd=800, cwnd=800)
        print(f"loss={loss:<4} -> sent={s.sent}, retrans={s.retransmitted}, dropped={s.dropped}, acks={s.acks}")
    print("解释：丢包会导致重传与等待，吞吐下降、尾延迟上升。")


def demo_flow_control_rwnd() -> None:
    print("\n=== 流量控制：接收窗口限制发送端（概念模拟） ===")
    for rwnd in [200, 400, 800]:
        s = simulate(loss_rate=0.0, rwnd=rwnd, cwnd=800)
        print(f"loss=0, rwnd={rwnd:<3}, cwnd=800 -> sent={s.sent}, retrans={s.retransmitted}")
    print("解释：接收端处理不过来时（rwnd 小），发送端必须降速，否则接收端缓存会被打爆。")


def congestion_control_concepts() -> None:
    print("\n=== 拥塞控制（概念要点） ===")
    print("拥塞控制的目标不是‘让单连接跑满’，而是‘让网络整体稳定’。")
    print("典型机制：慢启动、拥塞避免、快速重传/恢复（不同算法如 Reno/CUBIC/BBR 思路不同）。")
    print("架构联想：应用层的超时与重试如果不当，会与拥塞控制叠加，造成重试风暴与全网拥塞。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 只看带宽不看 RTT：RTT 高时要高吞吐需要更大的 in-flight（窗口/并发/批量）。")
    print("2) 丢包=网络差：有时是拥塞（队列溢出）导致丢包，应用层应做反压与限速。")
    print("3) 重试越多越好：重试会放大流量，必须结合超时、幂等、退避与熔断。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- TCP 可靠性来自序列号与 ACK；吞吐来自窗口；稳定性来自拥塞控制。")
    print("- 真实系统里，连接池、批量、异步化、反压都是在匹配‘RTT + 窗口 + 处理能力’。")
    print("- 面试常问：滑动窗口是什么？流量控制与拥塞控制区别？为什么丢包会导致吞吐下降？")


def main() -> None:
    demo_window_effect()
    demo_loss_and_retransmit()
    demo_flow_control_rwnd()
    congestion_control_concepts()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
