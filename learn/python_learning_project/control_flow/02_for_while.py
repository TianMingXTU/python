"""
文件名: 02_for_while.py
主题: 循环（for / while）与常用技巧（enumerate/zip/range）

学习目标:
1. 掌握 for/while 的基本用法与选择原则
2. 学会用 enumerate/zip 写出更少 bug 的循环
3. 理解 while 的典型使用场景（重试/读取流/状态机）

核心概念:
- for：遍历可迭代对象（更 Pythonic）
- while：条件驱动循环（更适合重试、读流）
- enumerate：同时拿到索引和元素，避免手写 i += 1
- zip：并行遍历多个序列

使用场景:
- 批处理：遍历列表/字典/文件行
- 重试：网络请求、读取资源直到成功或超时
"""

from __future__ import annotations

import time


def for_best_practices() -> None:
    print("=== 1) for：遍历集合 ===")
    names = ["alice", "bob", "carol"]

    # [概念] iteration（迭代）
    # 定义：for 循环基于 iterator protocol：先对对象调用 iter(...) 得到迭代器，再不断调用 next(...) 取值直到 StopIteration。
    # 在此处作用：for name in names 逐个读取列表元素，避免手写索引与边界处理，降低 off-by-one 风险。
    # 关联：
    # - generator：生成器也是迭代器的一种实现，支持惰性产生数据。
    # 数据流：names -> iter(names) -> next() 依次产出元素 -> 循环体执行 -> 迭代结束抛 StopIteration，for 自动捕获并退出。
    #
    # enumerate：避免 range(len(...)) 造成的索引错位
    for idx, name in enumerate(names, start=1):
        print(idx, name)

    # [概念] enumerate（带索引迭代）
    # 定义：enumerate(iterable, start=0) 产生 (index, element) 的迭代序列。
    # 在此处作用：让 idx 与 name 同步产生，避免手动维护 i += 1 或 range(len(...)) 的索引错位。
    # 关联：当你需要“序号展示/位置相关逻辑”时，enumerate 比手写索引更可靠。
    # 数据流：enumerate 包装底层迭代器 -> 每次 next 同时产出递增 index 和当前 element -> for 解包为 idx, name。
    #
    # zip：并行遍历（长度以最短为准）
    scores = [95, 60, 88]
    # [概念] zip（并行迭代）
    # 定义：zip(a, b, ...) 会把多个可迭代对象按位置配对，产出 (a1, b1, ...)；默认以最短的输入长度为终止条件。
    # 在此处作用：把 name 与 score 按相同位置组合，避免用索引同时访问两个列表时发生长度不一致/越界。
    # 关联：需要严格长度一致时，可先校验长度或使用 itertools.zip_longest（用填充值对齐）。
    # 数据流：zip 创建一个组合迭代器 -> 每次 next 分别从 names/scores 取一个元素组成 tuple -> for 解包并打印。
    for name, score in zip(names, scores):
        print(name, "=>", score)


def while_retry_demo() -> None:
    print("\n=== 2) while：重试场景 ===")

    # 一个“模拟不稳定操作”的函数：前两次失败，第三次成功
    attempts = {"count": 0}

    def flaky_operation() -> str:
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise RuntimeError("temporary failure")
        return "OK"

    max_retries = 5
    retry = 0
    # [概念] while loop（条件驱动循环）
    # 定义：while 在每轮开始前判断条件；条件为 True 执行循环体，否则退出。
    # 在此处作用：用 retry < max_retries 控制最大重试次数，避免无限重试导致卡死或放大故障。
    # 关联：
    # - exception handling：重试通常围绕“可恢复异常”进行（这里捕获 RuntimeError），其他异常应继续抛出。
    # - backoff：真实网络重试常用指数退避/抖动（jitter），避免雪崩。
    # 数据流：retry 初始为 0 -> 循环尝试调用 flaky_operation -> 成功则 return 结束；失败则捕获异常、retry+=1、sleep 后进入下一轮。
    while retry < max_retries:
        try:
            result = flaky_operation()
            print("success:", result, "after retries:", retry)
            return
        except RuntimeError as exc:
            retry += 1
            print("retry", retry, "because", exc)
            time.sleep(0.1)

    print("failed after max retries")


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 在 while 中忘记更新条件变量，导致死循环
    # 2) 用 range(len(list)) 手写索引，容易 off-by-one
    # 3) 在循环中修改正在遍历的容器（需要谨慎，通常用副本遍历或收集后统一修改）


def main() -> None:
    for_best_practices()
    while_retry_demo()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 优先用 for 遍历可迭代对象；while 适合条件驱动（重试/读流）。\n"
        "- enumerate/zip 是高频实用工具，能显著减少循环 bug。\n"
    )


if __name__ == "__main__":
    main()
