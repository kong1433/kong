# 2.1 requests 基础请求

## 这是什么

**requests** = Python 里调 HTTP 接口的库

```
Postman = 图形化点点点调接口
requests = 用代码调接口
```

---

## 讲解：为什么需要代码调接口

### Postman vs requests

| | Postman | requests |
|--|---------|----------|
| 操作方式 | 图形界面点点点 | 写代码跑 |
| 适合场景 | 调 1-2 个接口 | 调 100 个接口 |
| 重复执行 | 要手动再点 | 写个循环自动跑 |
| 集成到系统 | 不能 | 能（定时任务、CICD） |

### 简单理解

```python
# 这行代码 ≈ Postman 点 Send
response = requests.get("https://httpbin.org/get")

# response 就是返回的内容
print(response.status_code)  # 状态码
print(response.json())      # 返回的 JSON 数据
```

---

## 操作步骤

### 步骤 1：安装 requests

打开命令行/终端，输入：

```bash
pip install requests
```

验证安装成功：

```bash
python -c "import requests; print(requests.__version__)"
```

### 步骤 2：写第一个 GET 请求

新建文件 `test_requests.py`，内容：

```python
import requests

# GET 请求
response = requests.get("https://httpbin.org/get")

# 打印状态码
print("状态码:", response.status_code)

# 打印返回内容
print("返回数据:", response.json())
```

运行：

```bash
python test_requests.py
```

你应该看到：

```
状态码: 200
返回数据: {'url': 'https://httpbin.org/get', 'headers': {...}, ...}
```

### 步骤 3：POST 请求（带数据）

```python
import requests

# POST 请求，带 JSON 数据
data = {
    "username": "test",
    "password": "123456"
}

response = requests.post(
    "https://httpbin.org/post",
    json=data  # 自动设置 Content-Type: application/json
)

print("状态码:", response.status_code)
print("返回数据:", response.json())
```

运行后看返回里的 `json` 部分，应该能看到你发的 `username` 和 `password`。

### 步骤 4：带 Header

```python
import requests

headers = {
    "Authorization": "Bearer my-token-123",
    "X-Custom-Header": "hello"
}

response = requests.get(
    "https://httpbin.org/headers",
    headers=headers
)

print(response.json())
```

返回里应该有你自定义的 headers。

### 步骤 5：带查询参数

URL 后面 ?key=value&key2=value2 这种叫查询参数

```python
import requests

# 方式1：直接拼 URL
response = requests.get("https://httpbin.org/get?name=张三&age=25")

# 方式2：用 params（更清晰，自动处理编码）
params = {
    "name": "张三",
    "age": 25
}
response = requests.get("https://httpbin.org/get", params=params)

print(response.json()["args"])  # 打印查询参数部分
```

---

## 完整练习

### 练习：模拟用户登录

```python
import requests

# 1. 登录接口
login_data = {
    "username": "admin",
    "password": "admin123"
}

response = requests.post(
    "https://httpbin.org/post",
    json=login_data
)

print("=== 登录响应 ===")
print("状态码:", response.status_code)
print("返回数据:", response.json())

# 2. 用登录信息访问其他接口（这里还是用 httpbin 演示）
token = "mock-token-from-login"

headers = {
    "Authorization": f"Bearer {token}"
}

response2 = requests.get(
    "https://httpbin.org/headers",
    headers=headers
)

print("\n=== 带Token的请求 ===")
print("返回:", response2.json())
```

---

## 常见坑

| 报错 | 原因 | 解决方法 |
|------|------|---------|
| `ModuleNotFoundError` | 没装 requests | `pip install requests` |
| `ConnectionError` | 网络问题 | 检查网络、URL |
| `JSONDecodeError` | 返回不是 JSON | 先 `print(response.text)` 看看 |
| 乱码 | 编码问题 | 用 `response.encoding = 'utf-8'` |

---

## 本节小结

```
✅ 安装 requests
✅ requests.get() 发 GET 请求
✅ requests.post() 发 POST 请求，带 json= 参数
✅ 带 headers = {...}
✅ 带 params = {...} 查询参数
✅ response.status_code 看状态码
✅ response.json() 获取 JSON 数据
```

---

## 下一步

进入 [2.2_Session与Token/README.md](2.2_Session与Token/README.md)

学习如何保持登录状态（Session），以及如何处理 Token。
