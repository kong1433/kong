# 4.1 JSON 解析

## 这是什么

JSON 是接口之间传递数据的格式。解析就是"把 JSON 字符串变成 Python 能用的数据"。

---

## 讲解：JSON 长什么样

### 基础结构

```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "user_id": 123,
    "username": "zhangsan",
    "email": "zhang@example.com",
    "tags": ["vip", "active"],
    "profile": {
      "age": 25,
      "city": "北京"
    }
  }
}
```

### 对应 Python 的数据类型

| JSON | Python |
|------|--------|
| `123` | int |
| `"hello"` | str |
| `true / false` | bool |
| `null` | None |
| `[1, 2, 3]` | list |
| `{"key": "value"}` | dict |

### 访问数据

```python
data = {
    "code": 200,
    "data": {
        "user_id": 123,
        "username": "zhangsan",
        "tags": ["vip", "active"]
    }
}

# 访问顶层字段
print(data["code"])  # 200

# 访问嵌套字段
print(data["data"]["username"])  # zhangsan

# 访问数组
print(data["data"]["tags"][0])  # vip

# 访问嵌套对象
print(data["data"]["tags"][1])  # active
```

---

## 讲解：为什么接口用 JSON

```
Excel → CSV → 表格数据
程序 → JSON → 结构化数据

JSON 优点：
  ✅ 格式清晰，人类可读
  ✅ 所有语言都支持
  ✅ 嵌套结构（对象里可以有对象）
```

---

## 操作步骤

### 步骤 1：解析 HTTP 响应

```python
import requests

# 发请求
response = requests.get("https://httpbin.org/json")

# response.json() 自动解析 JSON
data = response.json()

print(type(data))  # <class 'dict'>
print(data)
```

### 步骤 2：遍历和筛选

```python
import requests

response = requests.get("https://httpbin.org/json")
data = response.json()

# 遍历字典
for key, value in data.items():
    print(f"{key}: {value}")

# 判断字段存在
if "slideshow" in data:
    print("有 slideshow 字段")

# 判断字段类型
if isinstance(data.get("slideshow"), dict):
    print("slideshow 是一个对象")
```

### 步骤 3：提取嵌套数据

```python
import requests

response = requests.get("https://httpbin.org/json")
data = response.json()

# 安全的取值方式（防止报错）
slideshow = data.get("slideshow", {})
title = slideshow.get("title", "")
author = slideshow.get("author", "")

print(f"标题: {title}")
print(f"作者: {author}")

# 遍历数组
slides = slideshow.get("slides", [])
for i, slide in enumerate(slides):
    print(f"第{i+1}页: {slide.get('title', '')}")
```

### 步骤 4：处理复杂嵌套

```python
# 模拟一个复杂接口返回
api_response = {
    "code": 200,
    "message": "success",
    "data": {
        "total": 3,
        "list": [
            {
                "id": 1,
                "name": "商品A",
                "price": 99.9,
                "tags": ["热卖", "推荐"],
                "seller": {
                    "id": 101,
                    "name": "店铺甲"
                }
            },
            {
                "id": 2,
                "name": "商品B",
                "price": 199.0,
                "tags": ["新品"],
                "seller": {
                    "id": 102,
                    "name": "店铺乙"
                }
            },
            {
                "id": 3,
                "name": "商品C",
                "price": 49.5,
                "tags": ["特价"],
                "seller": {
                    "id": 101,
                    "name": "店铺甲"
                }
            }
        ]
    }
}

# 1. 提取总条数
total = api_response.get("data", {}).get("total", 0)
print(f"总共 {total} 个商品")

# 2. 提取所有商品名称
products = api_response.get("data", {}).get("list", [])
for p in products:
    print(f"  - {p['name']} (¥{p['price']})")

# 3. 找出所有热卖商品
hot_items = [p for p in products if "热卖" in p.get("tags", [])]
print(f"热卖商品: {[p['name'] for p in hot_items]}")

# 4. 统计每个店铺的商品数
from collections import Counter
seller_ids = [p["seller"]["id"] for p in products]
seller_count = Counter(seller_ids)
print(f"店铺商品统计: {dict(seller_count)}")
```

### 步骤 5：构造请求数据

```python
# 反过来，把 Python 对象转成 JSON 字符串
import json

user_data = {
    "username": "test",
    "password": "123456",
    "profile": {
        "age": 25,
        "hobbies": ["读书", "运动"]
    }
}

# Python dict → JSON 字符串
json_str = json.dumps(user_data, ensure_ascii=False)
print(json_str)

# 带格式（美化输出）
pretty_json = json.dumps(user_data, ensure_ascii=False, indent=2)
print(pretty_json)

# 发送请求时 requests 会自动转换
import requests
response = requests.post(
    "https://httpbin.org/post",
    json=user_data  # 直接传 dict，requests 自动 json.dumps
)
```

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| KeyError | 字段不存在 | 用 `.get()` 安全取值 |
| TypeError: list indices | 当成 list 访问 | 先确认类型 |
| 乱码 | 编码问题 | `ensure_ascii=False` |
| `response.json()` 报错 | 返回不是 JSON | 先看 `response.text` |

---

## 本节小结

```
✅ response.json() 解析响应
✅ data["key"] 和 data.get("key") 访问数据
✅ 遍历 list 和 dict
✅ 安全的嵌套取值方式
✅ json.dumps() 和 json.loads() 互转
✅ 列表推导式筛选数据
```

---

## 下一步

进入 [4.2_字段对比/README.md](4.2_字段对比/README.md)

学习如何对比「接口返回的字段」和「你期望的字段」，发现差异。
