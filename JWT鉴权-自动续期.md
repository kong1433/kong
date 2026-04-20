# 3.2 Token 自动续期

## 这是什么

Token 有过期时间（比如2小时）。快过期时自动换新的，叫"自动续期"。

---

## 讲解：为什么需要自动续期

### 问题

```
场景：你写了个脚本，要跑8小时

❌ 不用续期：
  跑2小时 → Token过期 → 报错 → 手动重新登录 → 继续跑
  ...重复N次

✅ 用续期：
  跑8小时 → 自动续期 → 一直跑到底
```

### 续期策略

| 策略 | 适用场景 |
|------|---------|
| 快过期前刷新 | 长期运行任务 |
| 每次请求检查 | 通用方案 |
| 过期后重新登录 | 简单场景 |
| 双Token（Token + RefreshToken） | 安全性要求高 |

### 双Token 机制

```
┌─────────────────────────────────────────────────────────────┐
│                    双 Token 机制                             │
│                                                             │
│  AccessToken   ───▶  每次请求都带它    ───▶  有效期短（2小时）│
│                                                             │
│  RefreshToken  ───▶  只用来刷新AccessToken ──▶ 有效期长（7天）│
└─────────────────────────────────────────────────────────────┘
```

---

## 操作步骤

### 步骤 1：检测 Token 是否快过期

```python
import jwt
import datetime
import time

SECRET_KEY = "my-secret-key"

def is_token_expired(token, threshold_seconds=300):
    """检查Token是否即将过期（5分钟内）"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        exp = payload.get("exp")
        
        # 距离过期还有多少秒
        remaining = exp - time.time()
        
        print(f"Token剩余有效期: {remaining:.0f} 秒")
        
        # 剩余时间小于阈值，认为快过期
        return remaining < threshold_seconds
    except jwt.ExpiredSignatureError:
        return True  # 已经过期

# 测试
token = jwt.encode(
    {"user_id": 1, "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)},
    SECRET_KEY, algorithm="HS256"
)

print("检查1小时后的Token:")
result = is_token_expired(token)
print(f"快过期? {result}")
```

### 步骤 2：封装自动续期客户端

```python
import jwt
import datetime
import requests

SECRET_KEY = "my-secret-key"

class TokenManager:
    """Token 管理器，自动续期"""

    def __init__(self, login_url, username, password):
        self.login_url = login_url
        self.username = username
        self.password = password
        self.access_token = None
        self.refresh_token = None
        self.expires_at = None

    def login(self):
        """登录获取 Token"""
        # 实际项目中这里调真实登录接口
        # 模拟：生成 Token
        self.access_token = jwt.encode(
            {
                "user_id": 1,
                "username": self.username,
                "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)
            },
            SECRET_KEY, algorithm="HS256"
        )
        self.refresh_token = jwt.encode(
            {
                "user_id": 1,
                "type": "refresh",
                "exp": datetime.datetime.utcnow() + datetime.timedelta(days=7)
            },
            SECRET_KEY, algorithm="HS256"
        )
        return self.access_token

    def refresh(self):
        """刷新 AccessToken"""
        print("正在刷新 Token...")
        self.access_token = jwt.encode(
            {
                "user_id": 1,
                "username": self.username,
                "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)
            },
            SECRET_KEY, algorithm="HS256"
        )
        return self.access_token

    def is_expired(self):
        """检查是否过期（提前5分钟检测）"""
        if not self.access_token:
            return True
        try:
            payload = jwt.decode(self.access_token, SECRET_KEY, algorithms=["HS256"])
            remaining = payload["exp"] - datetime.datetime.utcnow().timestamp()
            return remaining < 300  # 5分钟
        except jwt.ExpiredSignatureError:
            return True

    def get_token(self):
        """获取有效 Token（快过期时自动刷新）"""
        if self.is_expired():
            self.refresh()
        return self.access_token


# 使用
manager = TokenManager(
    login_url="https://api.example.com/login",
    username="admin",
    password="123456"
)

# 登录
manager.login()

# 模拟：长时间运行的任务
for i in range(10):
    token = manager.get_token()
    print(f"第{i+1}次请求，使用Token: {token[:50]}...")
    # 模拟请求
    # requests.get("https://api.example.com/data", headers={"Authorization": f"Bearer {token}"})
```

### 步骤 3：用 RefreshToken 刷新

```python
import jwt
import datetime

SECRET_KEY = "my-secret-key"

def refresh_access_token(refresh_token):
    """用 RefreshToken 换取新的 AccessToken"""
    try:
        # 先验证 RefreshToken
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=["HS256"])
        
        if payload.get("type") != "refresh":
            return None, "Invalid token type"
        
        # 生成新的 AccessToken
        new_access = jwt.encode(
            {
                "user_id": payload["user_id"],
                "username": payload.get("username", "user"),
                "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)
            },
            SECRET_KEY, algorithm="HS256"
        )
        
        return new_access, None
        
    except jwt.ExpiredSignatureError:
        return None, "RefreshToken已过期，需要重新登录"
    except jwt.InvalidTokenError:
        return None, "RefreshToken无效"


# 测试
refresh_token = jwt.encode(
    {
        "user_id": 1,
        "type": "refresh",
        "exp": datetime.datetime.utcnow() + datetime.timedelta(days=7)
    },
    SECRET_KEY, algorithm="HS256"
)

new_token, error = refresh_access_token(refresh_token)
if error:
    print(f"错误: {error}")
else:
    print(f"新Token: {new_token[:50]}...")
```

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| 一直用同一个Token | 没检测过期 | 每次请求前检查 |
| 过期了还在用 | 检查逻辑写错了 | 加日志确认 is_expired 工作 |
| RefreshToken也过期了 | 有效期太长/太短 | 调整过期时间 |
| 刷新时并发冲突 | 多个请求同时刷新 | 加锁，只刷新一次 |

---

## 本节小结

```
✅ 知道为什么要自动续期（长任务不断）
✅ 知道双Token机制（AccessToken + RefreshToken）
✅ 能检测Token是否快过期
✅ 能实现自动刷新逻辑
✅ 能封装 TokenManager 类
```

---

## 下一步

进入 [4_字段校验/4.1_JSON解析/README.md](4_字段校验/4.1_JSON解析/README.md)

学习如何解析 JSON 数据，以及什么是正确的字段对比方式。
