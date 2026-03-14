"""
文件名: 03_math_random.py
主题: math 与 random（数学与随机）

学习目标:
1. 熟悉 math 常用函数（sqrt/floor/ceil/isclose）
2. 理解 random 的使用边界：它不是安全随机（加密请用 secrets）
3. 掌握随机种子（seed）在测试/复现中的价值

核心概念:
- 浮点比较：不要直接 ==，用 math.isclose
- 伪随机：random 可复现，适合模拟与测试
- 安全随机：secrets 用于 token/密码学相关

使用场景:
- 数据模拟：生成测试数据
- 游戏/抽样：随机选择
- 浮点误差处理：isclose
"""

from __future__ import annotations

import math
import random
import secrets


def demo_math() -> None:
    print("=== 1) math ===")
    print("sqrt(9) =", math.sqrt(9))
    print("floor(3.7) =", math.floor(3.7))
    print("ceil(3.1) =", math.ceil(3.1))

    a = 0.1 + 0.2
    print("0.1 + 0.2 =", a)
    # [概念] Floating Point Arithmetic（浮点数精度）
    # 定义：IEEE 754 标准导致的二进制浮点数精度误差（如 0.1 + 0.2 != 0.3）。
    # 在此处作用：演示直接用 == 比较浮点数的危险性，并展示正确做法。
    # 数据流：0.1 与 0.2 的二进制近似值相加 -> 产生微小误差 -> math.isclose 判断是否在容差范围内。
    print("a == 0.3 ?", a == 0.3)
    print("isclose(a, 0.3) ?", math.isclose(a, 0.3, rel_tol=1e-9, abs_tol=1e-9))


def demo_random() -> None:
    print("\n=== 2) random（可复现的伪随机）===")
    # [概念] Pseudo-random Seed（伪随机种子）
    # 定义：初始化伪随机数生成器（PRNG）的状态值。相同种子生成的随机序列永远一致。
    # 在此处作用：固定种子为 42，确保每次运行脚本输出的随机数列表完全相同（便于测试/调试）。
    # 数据流：Seed 42 -> 初始化 Mersenne Twister 状态 -> 生成确定性序列。
    random.seed(42)
    print("randint =", [random.randint(1, 10) for _ in range(5)])
    print("choice =", random.choice(["a", "b", "c"]))
    print("sample =", random.sample(range(100), k=5))

    print("\n=== 3) secrets（安全随机）===")
    # [概念] CSPRNG（密码学安全伪随机数生成器）
    # 定义：secrets 模块利用操作系统提供的熵源（如 /dev/urandom），生成的随机数不可预测。
    # 在此处作用：生成用于认证的 Token，防止被攻击者预测。
    token = secrets.token_urlsafe(16)
    print("token =", token)


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) 用 == 比较浮点：误差导致“看似相等却不等”
    # 2) 用 random 生成密码/token：不安全，应改用 secrets


def main() -> None:
    demo_math()
    demo_random()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 浮点比较用 isclose。\n"
        "- random 适合模拟与测试；安全场景用 secrets。\n"
        "- seed 能让随机结果可复现，便于测试与排查。\n"
    )


if __name__ == "__main__":
    main()

