# 3.1 JWT Token 基础

## 这是什么

**JWT** = JSON Web Token，一种常见的身份认证格式

**Token** = 服务器发给客户端的"身份证"，证明"你登录过了"

---

## 讲解：JWT 长什么样

### 格式

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxMjMsInVzZXJuYW1lIjoidGVzdCJ9.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

分为三段，用 `.` 分隔：
```
Header.Payload.Signature
 ①    ②      ③
```

### 三段分别是什么

**① Header（头部）**：
```json
{
  "alg": "HS256",    // 签名算法
  "typ": "JWT"       // 类型
}
```

**② Payload（载荷）**：
```json
{
  "user_id": 123,           // 用户ID
  "username": "test",       // 用户名
  "exp": 1710000000,        // 过期时间（时间戳）
  "iat": 1709996400         // 签发时间
}
```

**③ Signature（签名）**：
```
HMACSHA256(
  base64url(Header) + "." + base64url(Payload),
  密钥
)
```
服务端用密钥验证签名，确保 Token 没被篡改。

### 为什么要懂 JWT

```
你调的接口返回 401 了 → 原因是 Token
你换了个账号结果权限不对 → 原因可能是 Token 里的 role 字段
Token 过期了 → 要重新登录或刷新
```

---

## 讲解：完整的登录流程

```
┌─────────────────────────────────────────────────────────────┐
│                       登录流程                               │
│                                                             │
│  用户  ──POST登录──▶  服务器                                 │
│             {username, password}                            │
│                               │                              │
│                               ▼                              │
│                          验证通过                             │
│                               │                              │
│                               ▼                              │
│                    生成 Token（用密钥签名）                   │
│                               │                              │
│                               ▼                              │
│  用户  ◀──返回──────  服务器                                 │
│         {token: "eyJ..."}                                  │
│                                                             │
│  后续所有请求都带这个 Token                                   │
│  服务器用密钥验签，确认是合法用户                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 操作步骤

### 步骤 1：安装 PyJWT（Python 处理 JWT 的库）

```bash
pip install pyjwt
```

### 步骤 2：生成一个 Token

```python
import jwt
import datetime

# 密钥（实际项目中要保密，不能写死在代码里）
SECRET_KEY = "my-secret-key-12345"

# Token 内容
payload = {
    "user_id": 123,
    "username": "test",
    "role": "admin",
    "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)  # 2小时后过期
}

# 生成 Token
token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

print("生成的 Token:")
print(token)
```

### 步骤 3：验证 Token（解码）

```python
import jwt

SECRET_KEY = "my-secret-key-12345"
token = "上面步骤生成的Token"

try:
    # 解码验证
    payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    print("Token 有效！")
    print("Payload 内容:")
    print(payload)
except jwt.ExpiredSignatureError:
    print("Token 已过期")
except jwt.InvalidTokenError:
    print("Token 无效")
```

### 步骤 4：模拟完整登录流程

```python
import jwt
import datetime
import requests

SECRET_KEY = "my-secret-key-12345"

# 模拟：用户登录
def login(username, password):
    """
    实际项目中这里调真实登录接口
    这里用 httpbin 模拟
    """
    # 模拟：验证用户名密码
    if username == "admin" and password == "123456":
        # 生成 Token
        payload = {
            "user_id": 1,
            "username": username,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)
        }
        token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
        return {"code": 200, "token": token}
    return {"code": 401, "message": "用户名或密码错误"}


# 模拟：用 Token 获取用户信息
def get_user_info(token):
    """用 Token 获取用户信息"""
    try:
        # 验证 Token
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return {
            "code": 200,
            "user": {
                "user_id": payload["user_id"],
                "username": payload["username"]
            }
        }
    except jwt.ExpiredSignatureError:
        return {"code": 401, "message": "Token已过期"}
    except jwt.InvalidTokenError:
        return {"code": 401, "message": "Token无效"}


# 测试
print("=== 登录 ===")
result = login("admin", "123456")
print(result)

if result["code"] == 200:
    token = result["token"]
    
    print("\n=== 用Token获取用户信息 ===")
    user_result = get_user_info(token)
    print(user_result)
    
    print("\n=== 用过期Token获取 ===")
    expired_token = jwt.encode(
        {"user_id": 1, "exp": datetime.datetime.utcnow() - datetime.timedelta(hours=1)},
        SECRET_KEY, algorithm="HS256"
    )
    expired_result = get_user_info(expired_token)
    print(expired_result)
```

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| jwt.InvalidSignature | 密钥不对/被篡改 | 检查密钥是否一致 |
| jwt.ExpiredSignature | Token 过期了 | 重新登录获取新 Token |
| jwt.DecodeError | Token 格式损坏 | 重新获取 Token |
| 401 但 Token 看着对 | 算法不匹配 | 检查 HS256 还是 RS256 |

---

## 本节小结

```
✅ 知道 JWT 长什么样（Header.Payload.Signature）
✅ 知道 Payload 里有什么（user_id, exp过期时间）
✅ 会用 jwt.encode() 生成 Token
✅ 会用 jwt.decode() 验证 Token
✅ 知道 ExpiredSignatureError = Token过期
✅ 知道 InvalidSignatureError = Token被篡改
```

---

## 下一步

进入 [3.2_自动续期/README.md](3.2_自动续期/README.md)

学习 Token 快过期时自动刷新，不用每次手动重新登录。
