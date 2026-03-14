# Python Learning Project（从基础到进阶的可运行代码工程）

## 1. 项目介绍

本项目目标是把 Python 的核心知识体系（基础语法 → 数据结构 → 控制流程 → 函数 → 模块与包 → 面向对象 → 异常 → 文件 → 迭代器/生成器 → 装饰器 → 并发 → 底层机制 → 标准库 → 工程化 → 常见方向示例 → 高级主题）用一套结构清晰的代码工程串起来：

- 每个主题对应一个独立 `.py` 文件
- 每个文件都可独立运行（推荐用命令行运行，便于看输出）
- 每个文件都包含：
  - 学习目标、核心概念、使用场景
  - 基础示例 / 进阶示例 / 常见错误示例
  - 预期输出说明、常见坑提醒、总结

> 注意：`demos/` 目录中的部分示例依赖第三方库（Flask/FastAPI/numpy/pandas/requests/bs4 等）。
> 这些文件会在缺少依赖时给出安装提示并安全退出，不会导致整个项目不可运行。

---

## 2. 学习路线图（推荐顺序）

### 2.1 入门阶段（把语法和思维方式打牢）

1. `basics/`：解释器、变量与类型、运算符
2. `data_structures/`：字符串/列表/元组/字典/集合/collections
3. `control_flow/`：if/for/while、推导式
4. `functions/`：参数、闭包、递归、类型注解
5. `modules/`：import、包结构、`__init__.py`

### 2.2 进阶阶段（写出“可维护”的 Python）

6. `oop/`：类、继承、多态、魔法方法
7. `exceptions/`：异常体系、raise、自定义异常
8. `files/`：文件模式、with、路径处理
9. `iterators_generators/`：迭代协议、生成器
10. `decorators/`：装饰器、wraps、组合与类装饰器

### 2.3 高阶阶段（并发、机制与工程化）

11. `concurrency/`：线程/进程/协程，IO vs CPU 场景
12. `internals/`：引用机制、拷贝、GC、GIL、字节码
13. `stdlib/`：常用标准库“够用即学”
14. `engineering/`：虚拟环境、依赖、日志、配置、pytest、入口

### 2.4 方向入门与进阶主题

15. `demos/`：Web/数据分析/自动化/爬虫/面向接口
16. `advanced/`：descriptor、context manager、metaclass、AST、性能

---

## 3. 目录说明

```
python_learning_project/
├── README.md
├── requirements.txt
├── basics/
├── data_structures/
├── control_flow/
├── functions/
├── modules/
├── oop/
├── exceptions/
├── files/
├── iterators_generators/
├── decorators/
├── concurrency/
├── internals/
├── stdlib/
├── engineering/
├── demos/
└── advanced/
```

每个目录里的脚本采用 `01_...py` 这样的编号命名：你可以按编号顺序学习，也可以按需跳读。

---

## 4. 如何运行每个示例

### 4.1 推荐：直接运行某个文件

在 `python_learning_project/` 目录下执行：

```bash
python basics/03_variables_and_types.py
python data_structures/02_list_basics.py
python decorators/02_decorator_with_args_and_wraps.py
```

如果你使用 VS Code / PyCharm，直接打开文件运行也可以，但建议优先用命令行，输出更一致。

### 4.2 关于第三方依赖（demos/）

安装可选依赖（建议在虚拟环境内）：

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

如果你不想安装依赖，也可以先跳过 `demos/`，不影响主线学习。

### 4.3 统一入口（可选）

你也可以用统一入口列出/运行示例（适合在一个命令里切换示例）：

```bash
python -m python_learning_project.main --list
python -m python_learning_project.main --run basics/05_operators.py
```

### 4.4 运行测试（可选）

如果你安装了依赖（requirements.txt 包含 pytest），可以在项目根目录的上一级执行：

```bash
python -m pytest -q
```

---

## 5. 基础 vs 进阶（快速定位）

- 基础：`basics/` `data_structures/` `control_flow/` `functions/` `modules/`
- 进阶：`oop/` `exceptions/` `files/` `iterators_generators/` `decorators/`
- 高阶：`concurrency/` `internals/` `advanced/`
- 工程化：`engineering/`
- 方向示例：`demos/`

---

## 6. 学完之后可以做什么

建议用“最小可运行项目”把知识串起来（先小后大）：

- 写一个命令行工具：argparse + logging + 配置文件 + 单元测试
- 写一个数据处理脚本：pathlib + csv/json + itertools + 性能优化
- 写一个简单 Web 服务：FastAPI/Flask + pydantic（可选）+ 日志/配置
- 写一个爬虫：requests/aiohttp + 解析 + 重试/限速 + 持久化

---

## 7. 工程实践建议（贯穿整个仓库）

- 先“可运行”，再“更优雅”：每个文件先跑通，再重构成更好的结构
- 养成习惯：写函数签名、写类型注解、处理异常、写日志而不是 print
- 遇到概念不要背：改代码、观察输出、用 `id()` / `type()` / `dis` 验证直觉
- 学到并发时：不要“为了并发而并发”，先能解释 IO/CPU 场景差异
