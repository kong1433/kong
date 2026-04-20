# 4.2 字段对比

## 这是什么

字段对比 = 检查「接口返回的字段」和「你期望的字段」是否一致。

---

## 讲解：为什么要字段对比

### 场景

```
后端说："我已经加了 phone 字段"
你调接口 → 发现没有 phone
→ 字段对比发现问题！
```

### 对比什么

| 对比项 | 例子 | 发现问题 |
|--------|------|---------|
| 字段是否存在 | 少了 `phone` | 后端漏加了 |
| 字段类型 | `age` 应该是 int 返回了 string | 类型不匹配 |
| 字段值 | 期望 `"name": "张三"` 实际 `"name": "李四"` | 数据错 |
| 字段名拼写 | 期望 `user_name` 实际 `username` | 文档错误 |
| 必填 vs 选填 | 少了必填字段 | 校验不完整 |

---

## 讲解：常见的数据校验场景

### 场景1：新增字段验证

```python
# 你期望的字段
expected_fields = ["id", "name", "phone", "email"]

# 接口实际返回的
actual_fields = ["id", "name", "email"]  # 少了 phone

# 对比
missing = set(expected_fields) - set(actual_fields)
print(f"缺少字段: {missing}")  # {'phone'}
```

### 场景2：字段类型验证

```python
# 期望类型
schema = {
    "id": int,
    "name": str,
    "price": float,
    "tags": list
}

# 实际数据
data = {
    "id": "123",  # 应该是 int
    "name": "商品A",
    "price": 99.9,
    "tags": ["热卖"]
}

# 对比类型
for field, expected_type in schema.items():
    actual_value = data.get(field)
    if actual_value is not None:
        if not isinstance(actual_value, expected_type):
            print(f"字段 {field} 类型错误: 期望 {expected_type}, 实际 {type(actual_value)}")
```

---

## 操作步骤

### 步骤 1：基础字段存在性对比

```python
import requests

def compare_fields(expected: list, actual: dict):
    """对比字段是否存在"""
    actual_fields = list(actual.keys())
    
    # 缺少的字段
    missing = set(expected) - set(actual_fields)
    # 多余的字段
    extra = set(actual_fields) - set(expected)
    
    print(f"期望字段: {expected}")
    print(f"实际字段: {actual_fields}")
    print(f"缺少: {missing if missing else '无'}")
    print(f"多余: {extra if extra else '无'}")
    
    return len(missing) == 0 and len(extra) == 0


# 测试
response = requests.get("https://httpbin.org/json")
data = response.json()

print("=== httpbin 字段对比 ===")
compare_fields(["slideshow"], data)
```

### 步骤 2：完整的数据校验工具

```python
from typing import Any, Dict, List, Optional

class FieldValidator:
    """字段校验器"""

    def __init__(self):
        self.errors = []

    def reset(self):
        """重置错误"""
        self.errors = []

    def validate_field_exists(self, data: dict, field: str):
        """校验字段是否存在"""
        if field not in data:
            self.errors.append(f"缺少字段: {field}")

    def validate_field_type(self, data: dict, field: str, expected_type):
        """校验字段类型"""
        if field in data and data[field] is not None:
            if not isinstance(data[field], expected_type):
                self.errors.append(
                    f"字段 {field} 类型错误: 期望 {expected_type.__name__}, "
                    f"实际 {type(data[field]).name}"
                )

    def validate_field_value(self, data: dict, field: str, expected_value):
        """校验字段值"""
        if field in data:
            if data[field] != expected_value:
                self.errors.append(
                    f"字段 {field} 值错误: 期望 {expected_value}, 实际 {data[field]}"
                )

    def validate_required_fields(self, data: dict, required: list):
        """校验必填字段"""
        for field in required:
            self.validate_field_exists(data, field)

    def validate_schema(self, data: dict, schema: dict):
        """
        根据 schema 校验数据
        schema = {
            "field_name": {"type": str, "required": True, "value": None},
            "age": {"type": int, "required": True},
            "price": {"type": float, "required": False}
        }
        """
        # 校验必填
        for field, rules in schema.items():
            if rules.get("required", False):
                self.validate_field_exists(data, field)

        # 校验类型
        for field, rules in schema.items():
            if "type" in rules:
                self.validate_field_type(data, field, rules["type"])

        # 校验具体值
        for field, rules in schema.items():
            if "value" in rules and rules["value"] is not None:
                self.validate_field_value(data, field, rules["value"])

    def is_valid(self) -> bool:
        """是否校验通过"""
        return len(self.errors) == 0

    def get_report(self) -> str:
        """获取错误报告"""
        if self.is_valid():
            return "校验通过"
        return "\n".join([f"  - {e}" for e in self.errors])


# 使用
validator = FieldValidator()

# 模拟接口返回
api_response = {
    "code": 200,
    "message": "success",
    "data": {
        "id": 123,
        "username": "test",
        "email": "test@example.com"
        # 缺少 phone
    }
}

# 定义期望的 schema
schema = {
    "code": {"type": int, "required": True},
    "data": {"type": dict, "required": True},
    "data.id": {"type": int, "required": True},
    "data.username": {"type": str, "required": True},
    "data.phone": {"type": str, "required": True},  # 期望有 phone
}

# 简化版校验
validator.validate_required_fields(api_response, ["code", "data"])

# 校验嵌套
if "data" in api_response:
    validator.validate_required_fields(api_response["data"], ["id", "username", "phone"])

print("=== 校验结果 ===")
print(validator.get_report())
```

### 步骤 3：对比两份数据差异

```python
def deep_compare(expected: dict, actual: dict, path=""):
    """深度对比两份数据，返回差异"""
    differences = []
    
    # 检查期望中的每个键
    for key in expected:
        current_path = f"{path}.{key}" if path else key
        
        if key not in actual:
            differences.append(f"{current_path}: 期望有，实际没有")
        elif expected[key] != actual[key]:
            # 如果都是 dict，递归比较
            if isinstance(expected[key], dict) and isinstance(actual[key], dict):
                differences.extend(deep_compare(expected[key], actual[key], current_path))
            else:
                differences.append(
                    f"{current_path}: 期望 '{expected[key]}', 实际 '{actual[key]}'"
                )
    
    # 检查多余的键
    for key in actual:
        if key not in expected:
            current_path = f"{path}.{key}" if path else key
            differences.append(f"{current_path}: 期望没有，实际有")
    
    return differences


# 测试
expected_data = {
    "id": 1,
    "name": "张三",
    "profile": {
        "age": 25,
        "city": "北京"
    }
}

actual_data = {
    "id": 1,
    "name": "李四",  # 值不对
    "profile": {
        "age": 25,
        "city": "上海",  # 值不对
        "district": "朝阳区"  # 多了字段
    },
    "tags": ["vip"]  # 多了字段
}

diff = deep_compare(expected_data, actual_data)

print("=== 数据差异 ===")
for d in diff:
    print(f"  {d}")
```

### 步骤 4：生成对比报告

```python
import json
from datetime import datetime

class CompareReport:
    """生成字段对比报告"""

    @staticmethod
    def generate(expected: dict, actual: dict) -> str:
        """生成对比报告"""
        diff = deep_compare(expected, actual)
        
        report = f"""
{'='*50}
字段对比报告
{'='*50}
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*50}

预期字段数: {len(flatten_dict(expected))}
实际字段数: {len(flatten_dict(actual))}
差异数量: {len(diff)}

{'='*50}
详细差异
{'='*50}
"""
        if diff:
            for i, d in enumerate(diff, 1):
                report += f"{i}. {d}\n"
        else:
            report += "无差异，数据一致\n"
        
        return report


def flatten_dict(d: dict, parent_key: str = '', sep: str = '.') -> dict:
    """扁平化嵌套字典"""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)


# 生成报告
expected = {
    "code": 200,
    "data": {
        "user": {
            "id": 1,
            "name": "test",
            "phone": "13800138000"
        }
    }
}

actual = {
    "code": 200,
    "data": {
        "user": {
            "id": 1,
            "name": "test"
            # 缺少 phone
        }
    }
}

print(CompareReport.generate(expected, actual))
```

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| 对比不出来 | 数据结构不一样 | 先 flatten 扁平化 |
| 误报差异 | 字段顺序 | 对比时忽略顺序 |
| 嵌套数据漏了 | 没递归 | 用 deep_compare |

---

## 本节小结

```
✅ validate_field_exists() 检查字段存在
✅ validate_field_type() 检查字段类型
✅ validate_field_value() 检查字段值
✅ deep_compare() 深度对比两份数据
✅ 生成对比报告
```

---

## 下一步

进入 [5_FastAPI/5.1_快速入门/README.md](5_FastAPI/5.1_快速入门/README.md)

学习如何写自己的接口，理解后端是怎么工作的。
