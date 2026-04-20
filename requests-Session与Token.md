# 2.2 Session 与 Token 处理

## 这是什么

**Session** = 保持登录状态，让多个请求「认识」是同一个人

**Token** = 证明身份的"门禁卡"，每个请求都要带

---

## 讲解：为什么需要 Session

### 现实例子

```
你去银行办业务：
  1. 先刷身份证登录 ────▶ 拿到一个"会话"
  2. 查余额 ──────────▶ 用同一个会话
  3. 转账 ───────────▶ 还是同一个会话
  4. 不用每次都刷身份证

代码调接口也一样：
  1. 先登录 ──────────▶ 拿到 Token
  2. 查询 ───────────▶ 带 Token
  3. 提交 ───────────▶ 继续带 Token
```

### Session vs 不用 Session

**不用 Session（每个请求独立）**：

```python
import requests

# 请求1：登录
requests.post("http://api.com/login", json={"user": "xxx"})

# 请求2：查询（Token 可能忘了带）
requests.get("http://api.com/user")

# 问题：请求之间没有关联，Token 要手动管理
```

**用 Session（自动保持状态）**：

```python
import requests

# 创建一个会话对象
session = requests.Session()

# 请求1：登录
session.post("http://api.com/login", json={"user": "xxx"})

# 请求2：查询（Session 自动保持登录状态）
session.get("http://api.com/user")

# 请求3：提交（继续用同一个会话）
session.post("http://api.com/order", json={...})

# Session 自动处理 Cookie（有时候 Token 会存在 Cookie 里）
```

---

## 讲解：Token 的完整生命周期

```
┌─────────────────────────────────────────────────────────────┐
│                    Token 生命周期                            │
│                                                             │
│   1. 登录 ────▶ 获取 Token ────▶ 存储 Token                 │
│                                                             │
│   2. 带 Token 发请求 ────▶ 接口返回 200 OK                   │
│                                                             │
│   3. Token 过期 ────▶ 接口返回 401 ────▶ 刷新或重新登录      │
│                                                             │
│   4. Token 无效 ────▶ 接口返回 401 ────▶ 检查 Token 格式     │
└─────────────────────────────────────────────────────────────┘
```

---

## 操作步骤

### 步骤 1：使用 requests.Session()

新建文件 `session_demo.py`：

```python
import requests

# 创建 Session 对象
session = requests.Session()

# 设置默认 Headers（所有请求都会带）
session.headers.update({
    "Authorization": "Bearer test-token",
    "X-Request-From": "my-script"
})

# 第一个请求：带自定义 Header
response = session.get("https://httpbin.org/headers")
print("=== 请求1 ===")
print(response.json())

# 第二个请求：自动带上之前的 Headers
response2 = session.get("https://httpbin.org/get")
print("\n=== 请求2 ===")
print(response2.json())
```

运行看看返回的 headers。

### 步骤 2：模拟完整的登录+查询流程

```python
import requests

session = requests.Session()

# 1. 登录（POST）
login_data = {"username": "admin", "password": "admin123"}
login_response = session.post(
    "https://httpbin.org/post",
    json=login_data
)
print("登录状态码:", login_response.status_code)
print("登录返回:", login_response.json())

# 2. 从登录响应中提取 Token（实际项目中这样做）
# 这里模拟从返回中拿到 token
mock_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.mock-token"

# 3. 更新 Session 的 Authorization
session.headers.update({"Authorization": f"Bearer {mock_token}"})

# 4. 用新 Token 发请求
user_response = session.get("https://httpbin.org/headers")
print("\n=== 带Token的请求 ===")
print(user_response.json())
```

### 步骤 3：处理 Token 过期

import requests

# --- 第一步：定义刷新/获取 Token 的具体逻辑 ---
def refresh_token():
    """
    这部分必须根据你对接的实际 API 来写。
    通常是发一个 POST 请求到登录接口。
    """
    login_url = "https://api.example.com/login"
    payload = {
        "username": "your_user_name",
        "password": "your_password"
    }
    
    print("正在连接服务器获取新 Token...")
    response = requests.post(login_url, json=payload)
    
    if response.status_code == 200:
        # 假设服务器返回 {"token": "abc123xxx"}
        return response.json().get("token")
    else:
        raise Exception("登录失败，请检查账号密码")

# --- 第二步：封装重试逻辑 ---
def call_api_with_retry(session, url, method="GET", **kwargs):
    # 先尝试发一次请求
    response = session.request(method, url, **kwargs)

    # 如果发现过期（401）
    if response.status_code == 401:
        print("Token 已失效，尝试刷新...")
        new_token = refresh_token() # 获取真 Token
        
        # 把新 Token 更新到 Session 的“脑子里”
        session.headers.update({"Authorization": f"Bearer {new_token}"})
        
        # 拿着新 Token 再试一次
        print("使用新 Token 重新发送请求...")
        response = session.request(method, url, **kwargs)

    return response

# --- 第三步：正式启动 ---

# 1. 初始化 Session
my_session = requests.Session()

# 2. 初始 Token 可以先设为空，或者先手动刷一次
# my_session.headers["Authorization"] = "Bearer 初始化Token"

# 3. 像平常一样调用接口，它现在变“聪明”了，会自动处理过期
target_url = "https://api.example.com/user/data"
result = call_api_with_retry(my_session, target_url)

print("请求结果：", result.json())
```

### 步骤 4：完整练习 - 封装成工具类

import requests

class ApiClient:
    def __init__(self, base_url, username=None, password=None):
        self.base_url = base_url
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.token = None

    def set_token(self, token):
        """将 Token 保存到实例属性和 Session Header 中"""
        self.token = token
        self.session.headers.update({
            "Authorization": f"Bearer {token}"
        })

    def login(self):
        """
        登录获取 Token。
        如果初始化时传了用户名密码，这里可以直接用。
        """
        print("正在尝试登录...")
        # 注意：这里假设登录接口是 /login，具体根据你的 API 修改
        resp = self.session.post(
            f"{self.base_url}/login",
            json={"username": self.username, "password": self.password}
        )
        
        if resp.status_code == 200:
            data = resp.json()
            new_token = data.get("token", "")
            self.set_token(new_token)
            print("登录成功，Token 已更新。")
        else:
            print(f"登录失败，状态码: {resp.status_code}")
        return resp

    def request(self, method, path, **kwargs):
        """
        核心调度方法：处理所有请求，并支持 401 自动重试
        """
        url = f"{self.base_url}{path}"
        
        # 1. 发起第一次尝试
        response = self.session.request(method, url, **kwargs)

        # 2. 如果 Token 过期 (401)，且我们有账号密码，就尝试刷新
        if response.status_code == 401 and self.username:
            print("检测到 Token 过期，准备自动刷新...")
            login_resp = self.login()
            
            if login_resp.status_code == 200:
                # 3. 刷新成功，再次发起请求
                print("Token 刷新成功，重新发送原请求...")
                # 重新请求时，session 里的 headers 已经通过 set_token 更新过了
                response = self.session.request(method, url, **kwargs)
            else:
                print("自动刷新 Token 失败。")

        return response

    # 快捷方法，直接调用内部的 self.request
    def get(self, path, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self.request("POST", path, **kwargs)


# --- 启动演示 ---

# 1. 创建客户端实例，带上账号密码
client = ApiClient(
    base_url="https://api.example.com", 
    username="my_user", 
    password="my_password"
)

# 2. 发起业务请求
# 即使我们没有手动调 login()，如果服务器返回 401，它也会尝试自动登录一次
resp = client.get("/user/profile")

if resp.status_code == 200:
    print("获取数据成功:", resp.json())
else:
    print("最终请求失败:", resp.status_code)

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| 401 但 Token 明明带了 | Token 过期了 | 实现刷新机制 |
| 401 Token 刚拿到就报 | Token 格式错/Bearer空格 | 检查格式 |
| 请求没带 Token | Session 没有设置 headers | 记得 session.headers.update() |
| 多次请求越来越慢 | 每次都新建 Session | 复用 Session |

---

## 本节小结

```
✅ 知道什么是 Session（保持状态）
✅ 会用 requests.Session()
✅ 知道怎么从登录响应提取 Token
✅ 知道怎么处理 Token 过期（401 → 刷新 → 重试）
✅ 能封装简单的 ApiClient 类
```

---

## 下一步

进入 [2.3_超时与重试/README.md](2.3_超时与重试/README.md)

学习如何处理网络超时、请求失败自动重试。
