"""
文件名: 01_automation.py
主题: 工程自动化

学习目标:
1. 理解工程自动化的核心概念
2. 掌握代码格式化工具的使用
3. 理解静态代码检查的重要性
4. 掌握自动测试的配置和执行
5. 理解质量门禁的概念和实践

核心概念详解:
- 工程自动化: 利用工具和流程自动执行软件开发过程中的重复性任务
- 代码格式化: 自动调整代码格式以符合规范
- 静态代码检查: 在不运行代码的情况下分析代码质量
- 自动测试: 自动执行测试用例以验证代码功能
- 质量门禁: 在代码合并前执行的质量检查

相关概念:
- 持续集成: 频繁将代码集成到主分支并自动测试
- 持续交付: 确保代码随时可以部署到生产环境
- 构建工具: 自动化构建过程的工具
- 依赖管理: 管理项目依赖的工具

工程意义:
- 自动化可以减少人工错误，提高开发效率
- 标准化的代码格式和质量检查可以提高代码可维护性
- 自动测试可以快速发现和修复问题
- 质量门禁可以确保代码质量，防止问题进入主分支

架构关联:
- 工程自动化是现代软件工程的基础设施
- 良好的自动化流程可以支持系统的快速演进
- 自动化测试可以保证系统的稳定性
- 质量门禁可以维护代码库的健康状态

阅读建议:
- 重点理解自动化工具的配置和使用
- 关注如何构建完整的自动化流程
- 思考如何将自动化集成到开发工作流中
- 理解质量门禁的设置和执行
"""

# 工程自动化

## 基础示例: 自动化工具使用

### 1. 代码格式化

```python
# 代码格式化工具示例

# 使用 black 进行代码格式化
# 安装: pip install black
# 命令: black .

# 格式化前的代码
def bad_formatting():
    x=1+2
    if x>0:print("Positive")
    else: print("Negative")

# 格式化后的代码
def good_formatting():
    x = 1 + 2
    if x > 0:
        print("Positive")
    else:
        print("Negative")
```

### 2. 静态代码检查

```python
# 静态代码检查工具示例

# 使用 flake8 进行静态检查
# 安装: pip install flake8
# 命令: flake8 .

# 有问题的代码
def problematic_code():
    # 未使用的变量
    x = 10
    
    # 行过长
    result = 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10 + 11 + 12 + 13 + 14 + 15
    
    # 缩进错误
    if True:
    print("Indention error")

# 修复后的代码
def clean_code():
    # 移除未使用的变量
    
    # 行过长 - 拆分
    result = (
        1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10 +
        11 + 12 + 13 + 14 + 15
    )
    
    # 修复缩进
    if True:
        print("Correct indention")
```

### 3. 自动测试

```python
# 自动测试示例

# 使用 pytest 进行测试
# 安装: pip install pytest
# 命令: pytest

# 被测试的函数
def add(a, b):
    """加法函数"""
    return a + b

# 测试文件 test_add.py
def test_add():
    """测试加法函数"""
    assert add(1, 2) == 3
    assert add(-1, 1) == 0
    assert add(0, 0) == 0
```

## 工程示例: 完整自动化流程

### 1. 项目配置文件

```python
# setup.cfg 文件
"""
[metadata]
name = my_project
description = A sample project
version = 0.1.0

[options]
python_requires = >=3.8
packages = find:

[options.packages.find]
exclude = tests*

[flake8]
max-line-length = 88
extend-ignore = E203, W503

[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
```

### 2. 自动化脚本

```python
# automation_scripts.py
"""自动化脚本"""
import subprocess
import sys

def run_black():
    """运行 black 进行代码格式化"""
    print("Running black...")
    result = subprocess.run(["black", "."], capture_output=True, text=True)
    if result.returncode != 0:
        print("Black failed:", result.stderr)
        return False
    print("Black succeeded")
    return True

def run_flake8():
    """运行 flake8 进行静态检查"""
    print("Running flake8...")
    result = subprocess.run(["flake8", "."], capture_output=True, text=True)
    if result.returncode != 0:
        print("Flake8 failed:", result.stdout)
        return False
    print("Flake8 succeeded")
    return True

def run_pytest():
    """运行 pytest 进行测试"""
    print("Running pytest...")
    result = subprocess.run(["pytest"], capture_output=True, text=True)
    if result.returncode != 0:
        print("Pytest failed:", result.stdout)
        return False
    print("Pytest succeeded")
    return True

def main():
    """运行完整的自动化流程"""
    steps = [
        run_black,
        run_flake8,
        run_pytest
    ]
    
    for step in steps:
        if not step():
            print("Automation failed")
            sys.exit(1)
    
    print("All automation steps succeeded")

if __name__ == "__main__":
    main()
```

### 3. 质量门禁配置

```python
# pre-commit 配置
"""
# .pre-commit-config.yaml
repos:
-   repo: https://github.com/psf/black
    rev: 22.3.0
    hooks:
    -   id: black

-   repo: https://github.com/pycqa/flake8
    rev: 4.0.1
    hooks:
    -   id: flake8

-   repo: https://github.com/pytest-dev/pytest
    rev: 7.1.2
    hooks:
    -   id: pytest
"""
```

## 代码行间讲解

1. **代码格式化**
   - 为什么这样设计: 统一的代码格式可以提高代码可读性，减少团队成员之间的风格差异
   - 不这样写会有什么问题: 代码格式不一致会增加理解成本，影响团队协作
   - 体现的工程思想: 标准化原则，提高代码质量和可维护性

2. **静态代码检查**
   - 为什么这样设计: 静态检查可以在代码运行前发现潜在问题，减少运行时错误
   - 不这样写会有什么问题: 缺少静态检查可能导致潜在问题在运行时才被发现，增加调试成本
   - 体现的工程思想: 预防原则，提前发现和解决问题

3. **自动测试**
   - 为什么这样设计: 自动测试可以快速验证代码功能，确保修改不会破坏现有功能
   - 不这样写会有什么问题: 手动测试效率低，容易遗漏测试场景，无法保证代码质量
   - 体现的工程思想: 验证原则，确保代码功能正确

4. **质量门禁**
   - 为什么这样设计: 质量门禁可以确保只有通过质量检查的代码才能进入主分支
   - 不这样写会有什么问题: 低质量代码进入主分支会影响整个系统的稳定性和可维护性
   - 体现的工程思想: 质量保证原则，维护代码库的健康状态

5. **自动化流程**
   - 为什么这样设计: 自动化流程可以减少人工干预，提高开发效率，确保质量一致性
   - 不这样写会有什么问题: 手动执行流程容易出错，效率低，质量难以保证
   - 体现的工程思想: 自动化原则，提高开发效率和质量

## 常见误区说明

1. **误区1: 自动化工具会增加开发负担**
   - 实际情况: 虽然初期配置需要时间，但长期来看可以减少手动工作，提高开发效率
   - 改进建议: 从简单的自动化开始，逐步扩展，让团队适应自动化流程

2. **误区2: 自动化工具可以替代人工审查**
   - 实际情况: 自动化工具可以发现很多问题，但无法替代人工代码审查的深度和灵活性
   - 改进建议: 将自动化工具作为人工审查的补充，而不是替代

3. **误区3: 只在 CI/CD 中使用自动化工具**
   - 实际情况: 自动化工具应该在本地开发环境中也使用，提前发现问题
   - 改进建议: 配置 pre-commit 钩子，在提交代码前自动运行检查

4. **误区4: 测试覆盖率越高越好**
   - 实际情况: 测试覆盖率是一个指标，但不是唯一指标，关键是测试的质量和覆盖的场景
   - 改进建议: 关注测试的有效性，而不仅仅是覆盖率数字

5. **误区5: 自动化配置一次就够了**
   - 实际情况: 自动化配置需要根据项目需求和团队实践不断调整和优化
   - 改进建议: 定期回顾和更新自动化配置，确保其与项目需求匹配

## 面试问法

1. **什么是工程自动化？它在软件工程中有什么作用？**
   - 答案要点: 工程自动化是利用工具和流程自动执行软件开发过程中的重复性任务，作用包括提高开发效率、减少人工错误、保证代码质量等

2. **常用的代码质量工具有哪些？它们分别解决什么问题？**
   - 答案要点: black (代码格式化)、flake8 (静态检查)、pytest (测试)等，分别解决代码格式一致性、潜在问题发现、功能验证等问题

3. **如何构建一个完整的自动化流程？**
   - 答案要点: 包括代码格式化、静态检查、自动测试、质量门禁等步骤，通过配置文件和脚本实现自动化

4. **什么是质量门禁？它在持续集成中有什么作用？**
   - 答案要点: 质量门禁是在代码合并前执行的质量检查，确保只有通过质量检查的代码才能进入主分支，保证代码库的健康状态

5. **如何平衡自动化和开发效率？**
   - 答案要点: 选择合适的自动化工具，配置合理的检查规则，避免过度自动化导致的开发负担

## 总结

工程自动化是现代软件工程的重要组成部分，它可以提高开发效率、减少人工错误、保证代码质量。通过使用代码格式化工具、静态检查工具、自动测试工具和质量门禁，可以构建一个完整的自动化流程，确保代码的一致性、可靠性和可维护性。

## 延伸学习建议

1. **学习 CI/CD 工具**
   - 例如: GitHub Actions、Jenkins、GitLab CI
   - 学习如何配置和使用这些工具构建完整的 CI/CD 流程

2. **学习容器技术**
   - 例如: Docker
   - 了解如何使用容器技术实现环境一致性和部署自动化

3. **学习依赖管理工具**
   - 例如: pip、poetry、pipenv
   - 学习如何管理项目依赖，确保依赖的一致性和安全性

4. **学习监控和告警系统**
   - 例如: Prometheus、Grafana
   - 了解如何监控系统运行状态，及时发现和解决问题

5. **学习 DevOps 实践**
   - 了解 DevOps 的核心原则和实践方法
   - 学习如何将开发和运维流程整合，提高系统的交付速度和质量

通过以上学习，你将能够构建更加完善的工程自动化体系，为系统的快速迭代和稳定运行提供有力支持。