"""
文件名: 03_system_call_intro.py
主题: 系统调用入门：文件描述符、open/read/write/close 的受控访问

学习目标:
1. 通过 os.open/os.read/os.write/os.close 演示“类 UNIX 系统调用风格”
2. 观察错误用法带来的异常，理解文件描述符的生命周期
3. 阐明高层 API 与底层系统调用的关系
"""

import os
import time


def basic_fd_io():
    fd = os.open("syscall_fd.txt", os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    try:
        os.write(fd, b"hello via fd\n")
    finally:
        os.close(fd)
    fd = os.open("syscall_fd.txt", os.O_RDONLY)
    try:
        data = os.read(fd, 1024)
        print("读取内容:", data.decode().strip())
    finally:
        os.close(fd)
    os.remove("syscall_fd.txt")


def error_example_double_close():
    """
    错误示例：重复关闭同一文件描述符
    """
    fd = os.open("tmp.txt", os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    os.close(fd)
    try:
        os.close(fd)
    except OSError as e:
        print("重复关闭引发异常:", e)
    finally:
        try:
            os.remove("tmp.txt")
        except FileNotFoundError:
            pass


if __name__ == "__main__":
    basic_fd_io()
    error_example_double_close()
