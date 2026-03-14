"""
文件名: 04_program_startup_flow.py
主题: 程序从启动到运行的简化流程（加载→初始化→执行→退出）

学习目标:
1. 用可运行脚本模拟“装载→地址空间建立→入口执行→系统调用→退出”的抽象流程
2. 理解启动阶段的初始化成本与工程含义（配置、句柄、线程池、日志等）
3. 强调：本文件为教学模拟，真实流程由加载器/运行时/内核协同完成
"""

import time
import os
from pathlib import Path


def loader():
    """
    模拟“加载器”步骤：解析元数据、准备环境（概念）
    """
    print("[loader] 解析可执行元数据，准备地址空间（概念演示）")
    time.sleep(0.05)


def runtime_init():
    """
    模拟“运行时初始化”：建立堆、初始化库、准备全局结构（概念）
    """
    print("[runtime] 初始化运行时与库，注册退出钩子（概念演示）")
    time.sleep(0.05)


def main_entry():
    """
    模拟“程序入口”：执行业务主逻辑，期间会进行 I/O（系统调用）
    """
    print("[main] 进入主函数，执行计算与 I/O")
    # 简单 I/O：创建临时文件 -> 写入 -> 读取 -> 删除
    p = Path("startup_demo.txt")
    p.write_text("hello startup\n", encoding="utf-8")
    content = p.read_text(encoding="utf-8").strip()
    print("[main] 读取内容:", content)
    p.unlink()


def shutdown():
    """
    模拟“退出阶段”：释放资源、刷新缓冲、记录统计（概念）
    """
    print("[shutdown] 释放资源与句柄，刷新日志与指标（概念演示）")
    time.sleep(0.02)


if __name__ == "__main__":
    print("=== 程序启动到运行的简化流程（教学模拟）===")
    loader()
    runtime_init()
    main_entry()
    shutdown()
    print("说明：真实流程涉及加载器、链接器、内核创建进程/线程与虚拟地址空间等。")
