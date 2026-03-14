"""
文件名: 02_context_manager.py
主题: context manager（上下文管理器）——资源管理的统一抽象

学习目标:
1. 理解 with 的本质：调用 __enter__/__exit__ 管理资源生命周期
2. 会写一个自定义上下文管理器（类方式）
3. 会用 contextlib.contextmanager 写生成器式上下文管理器

核心概念:
- __enter__ 返回 as 绑定对象
- __exit__(exc_type, exc, tb) 决定是否吞异常（返回 True 表示吞掉）
- contextlib.contextmanager：用 yield 把 setup/teardown 写在一个函数里

使用场景:
- 文件/锁/连接：确保异常情况下也能释放资源
- 临时切换环境：修改 working directory、环境变量、日志级别
"""

from __future__ import annotations

from contextlib import contextmanager
import os
from pathlib import Path


class Pushd:
    # 一个真实且常见的上下文管理器：临时切换当前工作目录
    # [概念] context manager（上下文管理器）
    # 定义：context manager 是实现了 __enter__ / __exit__ 的对象，用于配合 with 把“进入/退出”逻辑绑定为一个可复用的资源管理协议。
    # 在此处作用：Pushd 把“切换到目标目录执行一段代码，然后无论成功/失败都切回原目录”封装起来，避免 try/finally 到处复制。
    # 关联：
    # - try/finally：with 的语义本质等价于 try/finally；__exit__ 对应 finally 的“收尾动作”。
    # - Exception handling：__exit__(exc_type, exc, tb) 能看到异常信息，并可选择吞掉异常（返回 True）或继续抛出（返回 False）。
    # 数据流（with 执行过程）：
    # 1) 计算 with 表达式得到管理器对象 Pushd(...)
    # 2) 调用 __enter__ 得到返回值绑定到 as 变量
    # 3) 执行 with 代码块
    # 4) 正常结束：调用 __exit__(None, None, None)
    # 5) 发生异常：调用 __exit__(exc_type, exc, tb)，若返回 True 则异常被吞掉，否则异常继续向外传播
    def __init__(self, target: Path) -> None:
        self._target = target
        self._original: Path | None = None

    def __enter__(self) -> Path:
        # [概念] __enter__（进入钩子）
        # 定义：__enter__ 是 with 在进入代码块前调用的钩子方法，返回值会绑定到 `as` 后面的变量。
        # 在此处作用：记录进入前的 cwd（作为退出时回滚依据），确保目标目录存在，然后切换当前进程工作目录。
        # 关联：
        # - os.chdir：切换“进程级”工作目录；这是全局状态，会影响后续相对路径解析，必须在 __exit__ 回滚。
        # - Path.cwd：读取当前工作目录；与 os.getcwd 一致但以 Path 形式返回。
        # 数据流：保存 Path.cwd() -> mkdir -> os.chdir(target) -> 返回 target 供 with 体内使用。
        self._original = Path.cwd()
        self._target.mkdir(parents=True, exist_ok=True)
        os.chdir(self._target)
        return self._target

    def __exit__(self, exc_type, exc, tb) -> bool:  # type: ignore[no-untyped-def]
        # [概念] __exit__（退出钩子）
        # 定义：with 退出时必调用 __exit__(exc_type, exc, tb)；参数携带异常三元组（若无异常则全为 None）。
        # 在此处作用：把 cwd 恢复到进入前的目录，保证 with 外部环境不被污染；这里选择“不吞异常”以便错误暴露。
        # 关联：
        # - swallow exception：返回 True 表示异常被管理器处理并吞掉；返回 False 表示异常继续抛出。
        # 数据流：
        # - 正常路径：__exit__(None, None, None) -> chdir(original) -> return False
        # - 异常路径：__exit__(E, e, tb) -> chdir(original) -> return False -> 异常继续向上抛
        assert self._original is not None
        os.chdir(self._original)
        # 返回 False 表示不吞异常：异常仍会向外抛出
        return False


@contextmanager
def temp_file(path: Path):
    # 生成器式上下文管理器：yield 之前是进入逻辑，yield 之后是退出逻辑
    # [概念] contextlib.contextmanager（生成器式上下文管理器）
    # 定义：被 @contextmanager 修饰的生成器函数，会被包装成一个 context manager：yield 前的代码对应 __enter__，yield 后的代码对应 __exit__。
    # 在此处作用：把“创建/提供临时文件路径 + 最终删除”写成一个函数，调用者只关心 with 块内如何使用该文件。
    # 关联：
    # - try/finally：yield 后通常放在 finally，保证异常情况下也会执行清理逻辑。
    # 数据流：
    # - 进入 with：执行到 yield，返回 yield 的值作为 `as p` 的绑定对象
    # - 退出 with：继续执行 yield 之后的代码；如果 with 内抛异常，异常会被注入到 yield 处（generator.throw），从而仍进入 finally 清理
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        yield path
    finally:
        if path.exists():
            path.unlink()


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    tmp_dir = project_root / "advanced" / "_tmp"

    print("=== 1) 类式上下文管理器：Pushd ===")
    print("cwd(before) =", Path.cwd())
    with Pushd(tmp_dir) as p:
        print("cwd(in) =", Path.cwd())
        (p / "a.txt").write_text("hello", encoding="utf-8")
    print("cwd(after) =", Path.cwd())

    print("\n=== 2) 生成器式上下文管理器：临时文件 ===")
    f = tmp_dir / "temp.txt"
    with temp_file(f) as p:
        p.write_text("tmp", encoding="utf-8")
        print("temp exists in with?", p.exists())
    print("temp exists after with?", f.exists())

    print(
        "\n=== 总结 ===\n"
        "- 上下文管理器把资源生命周期统一抽象出来：无论成功失败都能正确清理。\n"
        "- 类方式适合复杂状态；contextmanager 适合轻量场景。\n"
        "- __exit__ 返回 True 才会吞异常，默认不要吞异常。\n"
    )


if __name__ == "__main__":
    main()
