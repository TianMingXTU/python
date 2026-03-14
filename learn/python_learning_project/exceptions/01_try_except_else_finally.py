"""
文件名: 01_try_except_else_finally.py
主题: 异常处理（try/except/else/finally）

学习目标:
1. 掌握 try/except 捕获异常的基本方式
2. 理解 else/finally 的语义与最佳实践
3. 学会“只捕获你能处理的异常”，避免吞掉真实错误

核心概念:
- except 捕获异常后，应当给出清晰的处理策略（重试/降级/包装异常/记录日志）
- else：try 块没有异常时才执行，适合放“依赖成功结果的代码”
- finally：无论是否异常都会执行，适合做资源释放

使用场景:
- 解析输入：ValueError
- IO 操作：FileNotFoundError/PermissionError
- 网络请求：超时、连接错误（第三方库异常）
"""

from __future__ import annotations

from pathlib import Path


def parse_positive_int(text: str) -> int:
    # [概念] try/except（异常捕获与转换）
    # 定义：try 块中一旦抛出匹配的异常类型，就会跳转到对应 except 分支执行；未匹配则异常继续向上冒泡。
    # 在此处作用：先尝试 int(text)，如果类型/格式不对触发 ValueError，就在 except 中把底层异常转换为更友好的业务提示。
    # 关联：
    # - error translation：底层库抛出的错误信息往往偏底层，适合在边界处包装成领域内可理解的文案。
    # - exception chaining：通过 raise ... from ... 保留原始异常栈，方便排查根因。
    # 数据流：text 进入 try -> int(text) 成功且 n>0 则通过 else 分支返回；若 int 抛 ValueError 或 n<=0 触发手动 raise，则 except 捕获并重新 raise Validation ValueError。
    try:
        n = int(text)
        if n <= 0:
            raise ValueError("必须是正整数")
    except ValueError as exc:
        # 这里把“底层异常”转成更可读的错误信息
        # [概念] exception chaining（异常链）
        # 定义：raise NewError(...) from exc 会在新异常上挂上 __cause__，保留原始异常信息与栈；调试时能看到完整链路。
        # 在此处作用：上层只需感知“无法解析为正整数”，但开发者通过异常链仍可看到是 int(text) 失败还是手动校验失败。
        # 数据流：原始 ValueError 作为 exc 传入 -> 新的 ValueError(...) 被 raise 并标记 cause=exc -> 调用栈向上传播。
        raise ValueError(f"无法解析 {text!r} 为正整数") from exc
    else:
        # else 表示：没有异常时才执行
        return n


def read_text_file(path: Path) -> str:
    f = None
    try:
        # [概念] resource acquisition（资源获取）
        # 定义：打开文件/网络连接/锁等资源后，需要在任意退出路径上都能正确释放。
        # 在此处作用：先在 try 中获取文件句柄 f，再在 finally 中无论成功/失败都 close，避免泄漏。
        f = path.open("r", encoding="utf-8")
        return f.read()
    except FileNotFoundError as exc:
        # [概念] domain-specific message（领域化错误信息）
        # 定义：在边界层把底层异常包装成带路径信息的消息，让调用者更容易理解出错点。
        # 数据流：当文件不存在时 open 抛 FileNotFoundError -> except 捕获 exc -> 重新 raise 带路径的 FileNotFoundError 并保持异常链。
        raise FileNotFoundError(f"文件不存在：{path}") from exc
    finally:
        # finally 适合资源释放：不管成功失败都要关文件
        # [概念] finally（无条件清理）
        # 定义：finally 块无论 try/except 中是否发生异常、是否 return，都保证会执行；适合做资源释放/状态恢复。
        # 在此处作用：只要 f 成功打开过，就在 finally 中关闭，防止句柄泄漏或缓冲区未刷入磁盘。
        # 数据流：try 打开文件 -> 若正常读完或中途异常都会跳到 finally -> 检查 f 是否为 None -> 调用 f.close()。
        if f is not None:
            f.close()


def catch_multiple() -> None:
    print("=== 捕获多个异常 ===")
    for text in ("1", "0", "x"):
        try:
            print(text, "=>", parse_positive_int(text))
        except (ValueError, TypeError) as exc:
            # 多个异常用元组
            # [概念] multi-except（多个异常类型）
            # 定义：except (E1, E2) as exc 可以用一个分支同时处理多种“等价处理策略”的异常。
            # 在此处作用：演示如何在循环中统一处理 ValueError/TypeError，而不是为每种异常写重复代码。
            # 关联：若需要针对不同异常做不同处理，应拆成多个 except 分支，匹配顺序从专用到通用。
            # 数据流：parse_positive_int 抛出的 ValueError 被捕获；若内部逻辑改为可能抛 TypeError，同样会落入此分支，由统一的打印逻辑处理。
            print("error:", exc)


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) except Exception: 直接吞掉所有错误
    # 这会把编程错误（NameError/AttributeError）也吞掉，排查非常痛苦
    # [概念] overbroad except（过宽泛捕获）
    # 定义：使用 except Exception 或裸 except: 捕获几乎所有异常，包括编程错误（bug），会掩盖真实问题。
    # 在此处作用：演示 undefined_name 的 NameError 也被异常捕获，导致程序以“看似正常”的方式继续执行。
    # 关联：
    # - best practice：只捕获你能处理的异常类型；调试时可临时打印 traceback，但不要在最终代码中吞掉错误。
    # 数据流：执行 undefined_name 触发 NameError -> except Exception as exc 捕获 -> 打印一行文本 -> 程序继续运行而未失败退出。
    try:
        undefined_name  # type: ignore[name-defined]
    except Exception as exc:
        print("不推荐：捕获了所有异常 ->", type(exc).__name__)


def main() -> None:
    catch_multiple()

    print("\n=== finally 示例：读不存在的文件 ===")
    try:
        _ = read_text_file(Path("not_exists.txt"))
    except FileNotFoundError as exc:
        print("预期错误：", exc)

    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 只捕获你能处理的异常；避免粗暴 except Exception。\n"
        "- else 放“依赖 try 成功”的逻辑；finally 放资源释放。\n"
        "- raise ... from ... 保留异常链，定位更容易。\n"
    )


if __name__ == "__main__":
    main()
