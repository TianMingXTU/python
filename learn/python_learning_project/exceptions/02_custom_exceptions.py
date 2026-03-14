"""
文件名: 02_custom_exceptions.py
主题: raise 与自定义异常（让错误更“业务化”）

学习目标:
1. 学会定义自定义异常类型，并保留原始异常上下文
2. 理解何时应该 raise，何时应该返回错误码/None
3. 认识异常层级：自定义异常最好继承自 Exception（或更具体父类）

核心概念:
- 异常是控制流的一种：表达“正常流程无法继续”
- 自定义异常让上层更容易区分不同错误类别
- 异常链（raise ... from ...）保留根因

使用场景:
- 领域错误：余额不足、权限不足、订单状态非法
- 边界层：把底层错误包装成业务可理解的信息
"""

from __future__ import annotations

from dataclasses import dataclass


class AppError(Exception):
    # 项目级基类异常：统一被上层捕获与处理
    # [概念] custom base exception（项目级基类异常）
    # 定义：为项目定义一个统一的异常基类，所有业务相关错误都继承自它，方便在顶层做统一捕获与兜底处理。
    # 在此处作用：AppError 作为所有业务异常的根，让外层可以 except AppError: 做日志记录/统一错误响应。
    # 关联：
    # - hierarchy design：异常层级通常与领域模型对应，便于分类处理。
    # 数据流：后续 ValidationError/InsufficientBalance 等都继承自 AppError，被上层捕获时可统一识别为“应用内部错误”。
    pass


class ValidationError(AppError):
    # [概念] validation error（校验异常）
    # 定义：用于表达“输入数据不符合预期格式或约束”的错误类型，通常属于可预期、可提示用户修正的错误。
    # 在此处作用：parse_amount/Wallet.withdraw 中遇到非法金额等问题时抛出，供上层单独捕获并给出友好提示。
    # 关联：比直接抛 ValueError 更有语义，便于与其它 ValueError 区分。
    pass


class InsufficientBalance(AppError):
    def __init__(self, balance: float, required: float) -> None:
        # [概念] domain-specific exception（领域异常）
        # 定义：将业务规则违背（如余额不足）建模为具名异常类型，在异常对象上挂上关键上下文字段。
        # 在此处作用：把当前余额与需要金额保存在异常实例上，方便上层记录日志或根据缺口做业务决策（如建议充值）。
        # 关联：异常消息/属性即为 API 的一部分，应设计好以便上层使用。
        super().__init__(f"余额不足：balance={balance}, required={required}")
        self.balance = balance
        self.required = required


@dataclass
class Wallet:
    balance: float

    def withdraw(self, amount: float) -> None:
        # [概念] business invariant（业务不变量）通过异常表达
        # 定义：业务规则（如“金额必须为正”“不能透支”）在被破坏时，用异常而不是静默返回错误码来中断正常流程。
        # 在此处作用：对 amount<=0 抛 ValidationError，对余额不足抛 InsufficientBalance，让调用方必须显式处理这些情况。
        # 关联：
        # - fail-fast：尽早在边界层拒绝非法操作，避免内部状态进入不一致。
        # 数据流：调用 withdraw(amount) -> 若 amount<=0 抛 ValidationError -> 若余额不足抛 InsufficientBalance -> 否则从 balance 扣减并完成。
        if amount <= 0:
            raise ValidationError("amount 必须为正数")
        if self.balance < amount:
            raise InsufficientBalance(balance=self.balance, required=amount)
        self.balance -= amount


def parse_amount(text: str) -> float:
    try:
        value = float(text)
    except ValueError as exc:
        # [概念] wrapping low-level errors（包装底层错误）
        # 定义：在边界位置捕获标准库/第三方库异常，将其包装为自定义异常再向外抛出。
        # 在此处作用：把 ValueError("could not convert string to float") 转换成 ValidationError("金额格式非法")，更符合领域语言。
        # 关联：仍通过 raise ... from exc 保留原始异常用于调试。
        raise ValidationError(f"金额格式非法：{text!r}") from exc
    if value <= 0:
        raise ValidationError("金额必须为正数")
    return value


def main() -> None:
    w = Wallet(balance=10.0)
    print("init wallet =", w)

    for text in ("5", "100", "x"):
        try:
            amount = parse_amount(text)
            w.withdraw(amount)
            print("withdraw ok:", amount, "balance now:", w.balance)
        except ValidationError as exc:
            print("校验错误：", exc)
        except InsufficientBalance as exc:
            print("业务错误：", exc, "（可用于提示用户充值/降级处理）")

    print(
        "\n=== 总结 ===\n"
        "- 自定义异常让错误更贴近业务语义，便于上层分类处理。\n"
        "- raise ... from ... 保留根因，排查更快。\n"
        "- 异常用于“无法继续的情况”；不要把异常当成常规分支。\n"
    )


if __name__ == "__main__":
    main()
