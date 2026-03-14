"""
文件名: 01_configuration.py
主题: 配置管理

学习目标:
1. 理解配置管理的重要性
2. 理解配置文件的使用方法
3. 理解环境变量的使用方法
4. 理解多环境配置的实现方式
5. 理解敏感信息管理的最佳实践
6. 理解默认值与覆盖机制

核心概念详解:
- 配置管理：管理系统配置的过程，包括配置的存储、读取、更新和验证
- 配置文件：存储配置信息的文件，如JSON、YAML、INI等格式
- 环境变量：操作系统中存储的键值对，用于配置应用程序
- 多环境配置：为不同环境（如开发、测试、生产）提供不同的配置
- 敏感信息：如密码、API密钥等需要保护的信息
- 默认值与覆盖机制：当配置未指定时使用默认值，允许通过不同方式覆盖默认配置

相关概念:
- 环境隔离：将不同环境的配置分开，避免环境间的干扰
- 部署差异：不同环境的部署配置差异
- 配置验证：确保配置的有效性和一致性
- 配置版本控制：对配置进行版本管理
- 配置加密：对敏感配置进行加密保护

工程意义:
- 配置管理可以使应用程序更加灵活，适应不同的环境和需求
- 环境隔离可以避免不同环境间的配置冲突
- 敏感信息管理可以提高系统的安全性
- 合理的配置管理可以简化部署和维护过程
- 配置与代码分离可以使配置变更更加灵活，不需要修改代码

架构关联:
- 配置管理是系统架构的重要组成部分
- 微服务架构中，配置管理尤为重要，需要统一管理多个服务的配置
- 云原生环境中，配置管理通常与容器编排系统集成
- 配置管理可以影响系统的可扩展性和可维护性

阅读建议:
- 看代码时重点关注配置的加载和管理方式
- 运行代码时观察不同环境下的配置加载情况
- 思考如何在实际项目中设计和实现配置管理系统
"""

# 配置管理示例

# 1. 基本配置文件
# 配置文件是存储配置信息的文件，常见格式有JSON、YAML、INI等

import json
import os
from typing import Dict, Any, Optional

# 读取JSON配置文件
def read_json_config(file_path: str) -> Dict[str, Any]:
    """读取JSON配置文件
    
    Args:
        file_path: 配置文件路径
    
    Returns:
        配置字典
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

# 示例配置文件内容
"""
{
    "database": {
        "host": "localhost",
        "port": 3306,
        "username": "root",
        "password": "password"
    },
    "api": {
        "host": "0.0.0.0",
        "port": 8000,
        "debug": true
    }
}
"""

# 2. 环境变量
# 环境变量是操作系统中存储的键值对，用于配置应用程序

def get_env_variable(name: str, default: Optional[str] = None) -> str:
    """获取环境变量
    
    Args:
        name: 环境变量名称
        default: 默认值
    
    Returns:
        环境变量值
    """
    return os.environ.get(name, default)

# 3. 多环境配置
# 为不同环境（如开发、测试、生产）提供不同的配置

class Config:
    """配置基类"""
    def __init__(self):
        self.database = {
            "host": "localhost",
            "port": 3306,
            "username": "root",
            "password": "password"
        }
        self.api = {
            "host": "0.0.0.0",
            "port": 8000,
            "debug": True
        }

class DevelopmentConfig(Config):
    """开发环境配置"""
    def __init__(self):
        super().__init__()
        self.api["debug"] = True
        self.database["database"] = "dev_db"

class TestingConfig(Config):
    """测试环境配置"""
    def __init__(self):
        super().__init__()
        self.api["debug"] = False
        self.database["database"] = "test_db"

class ProductionConfig(Config):
    """生产环境配置"""
    def __init__(self):
        super().__init__()
        self.api["debug"] = False
        self.database["database"] = "prod_db"

# 根据环境变量获取配置
def get_config() -> Config:
    """根据环境变量获取配置
    
    Returns:
        配置对象
    """
    env = get_env_variable("ENVIRONMENT", "development")
    if env == "production":
        return ProductionConfig()
    elif env == "testing":
        return TestingConfig()
    else:
        return DevelopmentConfig()

# 4. 敏感信息管理
# 敏感信息如密码、API密钥等需要特殊保护

class SensitiveConfig:
    """敏感配置管理"""
    def __init__(self):
        # 从环境变量获取敏感信息，而不是硬编码在代码中
        self.database_password = get_env_variable("DATABASE_PASSWORD", "default_password")
        self.api_key = get_env_variable("API_KEY", "default_api_key")
        self.jwt_secret = get_env_variable("JWT_SECRET", "default_jwt_secret")

    def get_database_config(self):
        """获取数据库配置"""
        return {
            "host": "localhost",
            "port": 3306,
            "username": "root",
            "password": self.database_password
        }

# 5. 默认值与覆盖机制
# 当配置未指定时使用默认值，允许通过不同方式覆盖默认配置

class ConfigWithOverride:
    """带覆盖机制的配置"""
    def __init__(self):
        # 默认配置
        self.default_config = {
            "database": {
                "host": "localhost",
                "port": 3306,
                "username": "root",
                "password": "password"
            },
            "api": {
                "host": "0.0.0.0",
                "port": 8000,
                "debug": True
            }
        }
        
        # 从环境变量覆盖配置
        self._override_from_env()
    
    def _override_from_env(self):
        """从环境变量覆盖配置"""
        # 覆盖数据库配置
        if get_env_variable("DB_HOST"):
            self.default_config["database"]["host"] = get_env_variable("DB_HOST")
        if get_env_variable("DB_PORT"):
            self.default_config["database"]["port"] = int(get_env_variable("DB_PORT"))
        if get_env_variable("DB_USERNAME"):
            self.default_config["database"]["username"] = get_env_variable("DB_USERNAME")
        if get_env_variable("DB_PASSWORD"):
            self.default_config["database"]["password"] = get_env_variable("DB_PASSWORD")
        
        # 覆盖API配置
        if get_env_variable("API_HOST"):
            self.default_config["api"]["host"] = get_env_variable("API_HOST")
        if get_env_variable("API_PORT"):
            self.default_config["api"]["port"] = int(get_env_variable("API_PORT"))
        if get_env_variable("API_DEBUG"):
            self.default_config["api"]["debug"] = get_env_variable("API_DEBUG").lower() == "true"
    
    def get_config(self):
        """获取配置"""
        return self.default_config

# 6. 配置验证
# 验证配置的有效性和一致性

def validate_config(config: Dict[str, Any]) -> bool:
    """验证配置
    
    Args:
        config: 配置字典
    
    Returns:
        是否有效
    """
    # 验证数据库配置
    if "database" not in config:
        return False
    database = config["database"]
    if "host" not in database or "port" not in database:
        return False
    
    # 验证API配置
    if "api" not in config:
        return False
    api = config["api"]
    if "host" not in api or "port" not in api:
        return False
    
    return True

# 7. 配置管理最佳实践
# 1. 配置与代码分离
# 2. 使用环境变量存储敏感信息
# 3. 为不同环境提供不同的配置
# 4. 配置验证
# 5. 配置版本控制
# 6. 配置加密

# 8. 常见错误与反例

# 错误示例1：硬编码配置
DATABASE_PASSWORD = "password"  # 问题：密码硬编码在代码中，安全风险

# 错误示例2：环境变量使用不当
api_port = os.environ["API_PORT"]  # 问题：如果环境变量不存在，会抛出异常

# 错误示例3：缺乏配置验证
config = read_json_config("config.json")
db_host = config["database"]["host"]  # 问题：如果配置不存在，会抛出异常

# 错误示例4：配置文件包含敏感信息
"""
{
    "database": {
        "password": "secret_password"  # 问题：敏感信息存储在配置文件中
    }
}
"""

# 正确示例
class GoodConfig:
    """良好的配置管理"""
    def __init__(self):
        # 从环境变量获取配置，提供默认值
        self.database = {
            "host": get_env_variable("DB_HOST", "localhost"),
            "port": int(get_env_variable("DB_PORT", "3306")),
            "username": get_env_variable("DB_USERNAME", "root"),
            "password": get_env_variable("DB_PASSWORD", ""),
            "database": get_env_variable("DB_NAME", "app_db")
        }
        
        # 验证配置
        if not self.database["password"]:
            raise ValueError("数据库密码未设置")

# 运行示例
if __name__ == "__main__":
    print("=== 配置管理示例 ===")
    
    # 1. 环境变量示例
    print("\n1. 环境变量示例:")
    print(f"环境变量PATH: {get_env_variable('PATH', 'Not set')}")
    print(f"环境变量不存在时的默认值: {get_env_variable('NON_EXISTENT_VAR', 'Default value')}")
    
    # 2. 多环境配置示例
    print("\n2. 多环境配置示例:")
    config = get_config()
    print(f"当前环境配置: {type(config).__name__}")
    print(f"数据库配置: {config.database}")
    print(f"API配置: {config.api}")
    
    # 3. 敏感信息管理示例
    print("\n3. 敏感信息管理示例:")
    sensitive_config = SensitiveConfig()
    print(f"数据库配置: {sensitive_config.get_database_config()}")
    
    # 4. 默认值与覆盖机制示例
    print("\n4. 默认值与覆盖机制示例:")
    config_with_override = ConfigWithOverride()
    print(f"带覆盖的配置: {config_with_override.get_config()}")
    
    # 5. 配置验证示例
    print("\n5. 配置验证示例:")
    valid_config = {
        "database": {
            "host": "localhost",
            "port": 3306
        },
        "api": {
            "host": "0.0.0.0",
            "port": 8000
        }
    }
    invalid_config = {
        "database": {
            "host": "localhost"
        }
    }
    print(f"有效配置验证结果: {validate_config(valid_config)}")
    print(f"无效配置验证结果: {validate_config(invalid_config)}")

# 常见误区说明
# 1. 硬编码配置：将配置硬编码在代码中，难以修改和管理
# 2. 敏感信息暴露：将密码、API密钥等敏感信息存储在代码或配置文件中
# 3. 缺乏环境隔离：不同环境使用相同的配置，容易导致环境间的干扰
# 4. 配置验证不足：没有验证配置的有效性，可能导致运行时错误
# 5. 配置管理混乱：配置分散在多个地方，难以统一管理
# 6. 环境变量使用不当：没有提供默认值，或使用不存在的环境变量
# 7. 配置文件版本控制：将包含敏感信息的配置文件提交到版本控制系统

# 面试问法
# 1. 什么是配置管理？它在软件工程中的作用是什么？
# 2. 如何管理不同环境的配置？
# 3. 如何安全管理敏感信息？
# 4. 配置与代码分离的好处是什么？
# 5. 如何实现配置的默认值与覆盖机制？
# 6. 配置验证的重要性是什么？
# 7. 如何在容器化环境中管理配置？

# 总结
# 配置管理是软件工程中的重要组成部分，它可以使应用程序更加灵活，适应不同的环境和需求。
# 配置文件是存储配置信息的文件，常见格式有JSON、YAML、INI等。
# 环境变量是操作系统中存储的键值对，用于配置应用程序，特别适合存储敏感信息。
# 多环境配置为不同环境（如开发、测试、生产）提供不同的配置，避免环境间的干扰。
# 敏感信息管理需要特殊保护，避免硬编码在代码或配置文件中。
# 默认值与覆盖机制可以使配置更加灵活，允许通过不同方式覆盖默认配置。
# 配置验证可以确保配置的有效性和一致性，避免运行时错误。
# 合理的配置管理可以简化部署和维护过程，提高系统的可扩展性和可维护性。

# 延伸学习建议
# 1. 学习使用配置管理工具，如Consul、etcd、Vault等
# 2. 学习在容器化环境中管理配置，如Docker的环境变量和配置文件
# 3. 学习在云平台中管理配置，如AWS Parameter Store、Azure Key Vault等
# 4. 学习配置加密技术，保护敏感配置信息
# 5. 学习配置版本控制，跟踪配置的变更历史
# 6. 学习配置自动化，减少手动配置的错误
# 7. 参与大型项目，实践配置管理的最佳实践