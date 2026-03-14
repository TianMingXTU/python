"""
文件名: 01_file_basics.py
主题: 文件基础、元数据与顺序读写的概念

学习目标:
1. 理解文件与文件系统的基本抽象（数据与元数据）
2. 运行顺序写入与读取实验，观察行为与时间
3. 认识路径解析与权限是内核参与的过程（系统调用）

核心概念详解:
- 文件: 字节序列+元数据（大小、时间戳、权限、inode 等）
- 目录: 名字到 inode 的映射表（概念理解）
- 系统调用: open/read/write/close/stat 等受控入口

相关概念:
- 顺序 I/O vs 随机 I/O: 访问模式影响磁盘/缓存命中与吞吐
- 缓存/页缓存: OS 可能延迟写回或重排请求以优化吞吐

工程意义:
- 日志/数据文件的布局（顺序追加 vs 随机更新）强烈影响性能
- 元数据操作（频繁 stat/rename）也可能成为瓶颈

注意:
- 教学模拟：只做小文件演示；真实性能受硬件/文件系统实现影响
"""

import os
import time
from pathlib import Path


def write_and_read_demo():
    p = Path("fs_demo.txt")
    data = "hello file system\n" * 1000

    t0 = time.perf_counter()
    with p.open("w", encoding="utf-8") as f:
        f.write(data)
    t_write = (time.perf_counter() - t0) * 1000

    st = os.stat(p)
    print(f"写入完成: 大小={st.st_size} 字节, mtime={time.ctime(st.st_mtime)}, 写入耗时约 {t_write:.1f} ms")

    t0 = time.perf_counter()
    with p.open("r", encoding="utf-8") as f:
        content = f.read()
    t_read = (time.perf_counter() - t0) * 1000
    print(f"读取完成: 读取 {len(content)} 字符, 读取耗时约 {t_read:.1f} ms")

    try:
        p.unlink()
    except FileNotFoundError:
        pass


def error_example_not_closing():
    """
    错误示例：忘记关闭文件可能导致资源泄漏与数据未落盘
    Python 的 with 上下文可自动 close；工程上应养成习惯。
    """
    print("\n=== 错误示例：未正确关闭文件（演示用，不实际泄漏）===")
    f = open("fs_tmp.txt", "w", encoding="utf-8")
    f.write("forget to close\n")
    # 正确做法：使用 with 或显式 f.close()
    f.close()
    os.remove("fs_tmp.txt")
    print("解释：未关闭可能持有文件描述符，耗尽资源或导致数据未及时刷盘。")


if __name__ == "__main__":
    print("=== 文件基础与顺序 I/O 演示 ===")
    write_and_read_demo()
    error_example_not_closing()
