"""
文件名: 01_descriptor.py
主题: descriptor（描述符）——属性访问背后的机制

学习目标:
1. 理解描述符是什么：实现 __get__/__set__/__delete__ 的对象
2. 理解为什么 Python 需要它：把“属性访问逻辑”复用为可组合组件
3. 认识它在真实工程中的影子：property、ORM 字段、校验器、lazy 属性

核心概念:
- 描述符协议：__get__/__set__/__delete__
- 数据描述符（同时实现 __get__ + __set__）优先级高于实例字典
- 非数据描述符（只有 __get__）优先级低于实例字典

使用场景:
- 属性校验：写入时校验类型/范围
- 延迟计算：第一次访问计算，后续缓存
- 框架字段：Django/SQLAlchemy 等都基于类似机制
"""

from __future__ import annotations


class PositiveInt:
    # [概念] Descriptor（描述符）
    # 定义：Descriptor 是实现了 descriptor protocol 的对象（实现 __get__ / __set__ / __delete__ 中的一个或多个）。
    #      当它作为“类属性”出现在类字典里时，Python 的属性访问流程会优先调用这些钩子方法，而不是直接读写实例的 __dict__。
    # 在此处作用：PositiveInt 作为“字段校验器”，把“写入时类型/范围校验 + 存取逻辑”封装成可复用组件。
    # 关联：
    # - property：property 本质上是一个常用的 non-data descriptor（主要实现 __get__，可选 __set__/__delete__）。
    # - __getattribute__/__setattr__：实例属性访问最终都会走到这两个入口，再决定是否触发 descriptor。
    # 数据流：
    # - 读取：p.stock -> Product.__getattribute__("stock") -> 在 Product.__dict__ 找到 PositiveInt 实例 -> 调用 __get__(instance=p, owner=Product)
    # - 写入：p.stock = 10 -> Product.__setattr__("stock", 10) -> 找到 PositiveInt（data descriptor）-> 调用 __set__(instance=p, value=10)
    def __set_name__(self, owner: type, name: str) -> None:
        # [概念] __set_name__（PEP 487）
        # 定义：当“包含 descriptor 的类”创建完成时，Python 会对类字典里的 descriptor 依次调用 __set_name__(owner, name)。
        # 在此处作用：记录“对外暴露的属性名”和“对内存储的私有字段名”，让外部访问走 stock，但内部实际写入 _stock。
        # 关联：
        # - metaclass（type）：类创建由 type 完成，__set_name__ 就发生在这个“类构造阶段”。
        # - data descriptor 优先级：绑定好 name 后，__get__/__set__ 才能精确读写同名槽位。
        # 数据流：执行 class Product: ... 时，先执行类体得到 attrs 字典；type.__new__ 创建类对象后，回调 __set_name__ 完成绑定。
        self._name = name
        self._storage_name = f"_{name}"

    def __get__(self, instance, owner=None):  # type: ignore[no-untyped-def]
        # [概念] __get__（descriptor read hook）
        # 定义：当访问 attribute（例如 p.stock）且类字典中对应对象实现了 __get__ 时，会调用 __get__(instance, owner)。
        # 在此处作用：把“读取 stock”统一转为“读取 instance.__dict__ 中的真实存储值”，并支持从类上访问（instance 为 None）。
        # 关联：
        # - data descriptor vs non-data descriptor：是否实现 __set__ 会影响与 instance.__dict__ 的优先级关系。
        # - instance is None：当用 Product.stock 访问时，__get__ 会收到 instance=None，常用于返回 descriptor 自身或元数据。
        # 数据流：
        # - Product.stock -> __get__(instance=None, owner=Product) -> 返回 self（便于调试/反射）
        # - p.stock -> __get__(instance=p, owner=Product) -> 读取 p.__dict__[self._storage_name]
        if instance is None:
            return self
        return instance.__dict__.get(self._storage_name)

    def __set__(self, instance, value: int) -> None:
        # [概念] __set__（descriptor write hook）
        # 定义：当对 attribute 赋值（p.stock = value）且类字典中对象实现了 __set__ 时，会调用 __set__(instance, value)。
        # 在此处作用：在写入前做强校验（类型必须是 int 且排除 bool、值必须 > 0），通过后再落到 instance.__dict__。
        # 关联：
        # - bool 是 int 的子类：isinstance(True, int) 为 True，所以这里显式排除 bool，避免把 True 当作 1 写入。
        # - raise：用异常作为“输入不合法”的控制流，让错误在入口处 fail fast。
        # 数据流：
        # - p.stock = 10 -> __set__ 校验通过 -> p.__dict__["_stock"] = 10（外部看不到这个字段，避免被同名键轻易覆盖）
        # - p.stock = 0 -> __set__ 抛 ValueError -> 调用方捕获或程序终止，避免脏数据进入对象状态
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError(f"{self._name} 必须是 int（不包含 bool）")
        if value <= 0:
            raise ValueError(f"{self._name} 必须为正数")
        instance.__dict__[self._storage_name] = value


class Product:
    # 这是一个“字段校验器”式的描述符：多个字段可复用同一逻辑
    stock = PositiveInt()

    def __init__(self, name: str, stock: int) -> None:
        # [概念] attribute assignment（属性赋值触发 descriptor）
        # 定义：当类属性中存在 data descriptor（实现 __set__），实例属性赋值会优先调用 descriptor.__set__，而不是直接写 __dict__。
        # 在此处作用：self.stock = stock 会触发 PositiveInt.__set__，从而把校验逻辑强制执行在对象状态写入之前。
        # 关联：
        # - 封装：校验逻辑不散落在各个业务构造函数里，而被封装进可复用的 descriptor。
        # - 数据一致性：对象一旦构造成功，stock 就保证满足约束（>0 且类型正确）。
        # 数据流：__init__ 接收外部输入 stock -> 触发 __set__ 校验 -> 写入 self.__dict__["_stock"] 完成状态初始化。
        self.name = name
        self.stock = stock


def data_vs_non_data_descriptor() -> None:
    print("=== 1) 数据描述符优先级 ===")
    p = Product("apple", 10)
    print("p.stock =", p.stock)

    # 即使你强行往 __dict__ 里塞同名字段，数据描述符仍会拦截访问
    # [概念] data descriptor precedence（数据描述符优先级）
    # 定义：实现了 __set__ 的 descriptor 是 data descriptor；在属性查找顺序中，它的优先级高于 instance.__dict__。
    # 在此处作用：即便我们手工写入 p.__dict__["stock"]=9999，读取 p.stock 时仍会调用 PositiveInt.__get__，并读取私有字段 _stock，因此不会被同名键影响。
    # 关联：
    # - non-data descriptor（仅 __get__）：若没有 __set__，则 instance.__dict__ 会覆盖它（更容易被实例字段“遮蔽”）。
    # 数据流：p.stock -> 先命中 Product.stock（data descriptor）-> __get__ -> 读 p.__dict__["_stock"] -> 返回 10（忽略 p.__dict__["stock"] 的干扰）。
    p.__dict__["stock"] = 9999
    print("p.__dict__['stock'] forced to 9999, p.stock =", p.stock)


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) 在 __get__/__set__ 里递归访问同名属性会无限递归
    # bad: instance.stock = value （会再次触发 __set__）
    # 正确：读写 instance.__dict__ 或用另一个私有字段名保存值

    # 2) 描述符对初学者心智负担大：先掌握 property，再理解 descriptor 会更顺滑


def main() -> None:
    data_vs_non_data_descriptor()

    print("\n=== 2) 校验演示 ===")
    try:
        _ = Product("banana", 0)
    except ValueError as exc:
        print("预期错误：", exc)

    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 描述符把“属性访问/赋值逻辑”抽成可复用组件。\n"
        "- property 本质就是描述符的一种常见封装。\n"
        "- 框架字段/校验/ORM 常大量使用描述符思想。\n"
    )


if __name__ == "__main__":
    main()
