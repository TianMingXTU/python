"""
文件名: 02_parameters.py
主题: 参数（位置/默认/关键字/*args/**kwargs）

学习目标:
1. 理解位置参数、默认参数、关键字参数的规则
2. 掌握 *args/**kwargs 的使用场景（转发参数/可变参数）
3. 识别默认参数的常见坑（可变默认值）

核心概念:
- 默认参数在“函数定义时”求值，不是调用时
- *args 收集多余位置参数为 tuple
- **kwargs 收集多余关键字参数为 dict

使用场景:
- 封装第三方库：把参数透传给底层函数
- 设计 API：用关键字参数提升可读性
"""

from __future__ import annotations


def build_url(host: str, port: int = 80, *, use_https: bool = False) -> str:
    # [概念] parameters & arguments（形参与实参）
    # 定义：函数定义里的参数叫“形参”，调用时传入的值叫“实参”；Python 支持位置传参与关键字传参。
    # 在此处作用：host/port/use_https 构成 URL 生成的输入契约；调用者通过参数把“目标主机/端口/协议”流入函数内部。
    # 关联：
    # - default argument：port=80/use_https=False 是默认值，使调用更简洁，同时保留可覆盖能力。
    # - keyword-only：* 之后的参数必须用关键字传入，提高调用可读性并减少参数顺序误传。
    # 数据流：调用 build_url(...) -> 解释器把实参绑定到形参（按位置/关键字规则）-> 计算 scheme -> f-string 生成 URL 字符串返回。
    #
    # [概念] keyword-only parameters（仅关键字参数）
    # 定义：在参数列表中使用 *，其后的参数只能通过 name=value 的方式传入。
    # 在此处作用：use_https 只能写成 use_https=True/False，避免 build_url("x", 443, True) 这种“读不出含义”的调用。
    # 关联：大型 API 倾向多用关键字参数，让调用更自解释。
    # 数据流：调用点显式提供 use_https -> 绑定到形参 use_https -> 影响 scheme 的选择。
    #
    # * 后面的参数只能用关键字传入：强制调用方写清楚含义
    scheme = "https" if use_https else "http"
    return f"{scheme}://{host}:{port}"


def sum_all(*nums: int) -> int:
    # [概念] *args（可变位置参数）
    # 定义：参数名前的 * 会把多余的位置实参收集为一个 tuple（这里是 nums: tuple[int, ...]）。
    # 在此处作用：允许 sum_all(1,2,3...) 这种调用，把一组数字作为一个序列流入函数内部统一累加。
    # 关联：
    # - unpacking call：调用方也可用 sum_all(*some_list) 把序列拆成位置参数传入。
    # 数据流：调用时把多个 int 实参打包成 nums(tuple) -> for 遍历 nums -> 累加到 total -> return total。
    total = 0
    for n in nums:
        total += n
    return total


def forward_kwargs(**kwargs: str) -> None:
    # [概念] **kwargs（可变关键字参数）
    # 定义：参数名前的 ** 会把多余的关键字实参收集为一个 dict（这里是 kwargs: dict[str, str]）。
    # 在此处作用：模拟“参数转发”场景：上层函数接收不定配置并透传给下层（日志、HTTP 请求、数据库连接等）。
    # 关联：
    # - forwarding：常见写法是 inner(**kwargs) 把收集到的配置再次展开传递。
    # 数据流：调用 forward_kwargs(timeout="3", retry="2") -> 解释器收集为 kwargs dict -> print 读取并输出。
    #
    # 真实场景：封装日志/请求等函数时透传配置
    print("收到 kwargs =", kwargs)


def append_item_bad(item: int, bucket: list[int] = []) -> list[int]:  # noqa: B006
    # [概念] default argument evaluation time（默认参数求值时机）
    # 定义：Python 的默认参数在“函数定义时”求值并绑定到函数对象上，而不是每次调用时重新创建。
    # 在此处作用：bucket 的默认值 [] 只创建一次，后续多次调用 append_item_bad 都会共享同一个 list，导致跨调用串数据。
    # 关联：
    # - mutability：list 是可变对象，append 会原地修改它，使“共享默认值”的副作用可见。
    # 数据流：定义函数时创建默认 list -> 第一次调用 append 修改该 list -> 第二次调用继续在同一 list 上 append -> 输出累积结果。
    #
    # 常见坑：可变默认值会在多次调用之间共享
    bucket.append(item)
    return bucket


def append_item_good(item: int, bucket: list[int] | None = None) -> list[int]:
    # [概念] sentinel value（哨兵值）与“每次调用新建”
    # 定义：用 None 作为“未提供 bucket”的哨兵值，在函数体内按需创建新对象，避免共享可变默认值。
    # 在此处作用：当 bucket is None 时创建新 list，保证每次调用在默认情况下互不影响；若调用方显式传入 bucket，则在该容器上追加。
    # 关联：
    # - API design：允许调用方决定是否复用同一个 bucket（传入 list）或让函数自建（不传）。
    # 数据流：调用 append_item_good(1) -> bucket 为 None -> 新建 [] -> append -> 返回；调用 append_item_good(2) 再次新建 [] -> 不共享。
    #
    # 正确做法：默认值用 None，再在函数内部创建新对象
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket


def main() -> None:
    print("=== 1) 位置/默认/关键字参数 ===")
    print(build_url("example.com"))
    print(build_url("example.com", 443, use_https=True))

    print("\n=== 2) *args ===")
    print("sum_all(1,2,3) =", sum_all(1, 2, 3))

    print("\n=== 3) **kwargs ===")
    forward_kwargs(timeout="3", retry="2")

    print("\n=== 4) 默认参数坑：可变默认值 ===")
    print("bad 1st =", append_item_bad(1))
    print("bad 2nd =", append_item_bad(2), "（共享同一个默认 list）")
    print("good 1st =", append_item_good(1))
    print("good 2nd =", append_item_good(2), "（每次调用各自新建 list）")

    print(
        "\n=== 总结 ===\n"
        "- 关键字参数让调用更可读；必要时用 * 强制关键字。\n"
        "- *args/**kwargs 常用于可变参数与参数转发。\n"
        "- 默认参数不要用可变对象；用 None + 函数内初始化。\n"
    )


if __name__ == "__main__":
    main()
