# 5.2 接口转发（中转服务）

## 这是什么

接口转发 = 把 A 接口的数据拿来，转换格式，再给 B 接口用。

```
真实场景：
  第三方支付API → 转换格式 → 你的系统
  老系统接口   → 转换格式 → 新系统
  
学习场景：
  httpbin.org  → 转换字段 → 你的格式
```

---

## 讲解：为什么要做接口转发

### 场景1：格式转换

```
第三方返回：
  {"userName": "张三", "UserId": 123}

你的系统需要：
  {"username": "张三", "user_id": 123}
  
→ 需要转换字段名！
```

### 场景2：数据聚合

```
用户接口返回基本信息
订单接口返回订单列表
→ 转发层聚合后一次返回
```

### 场景3：Mock（模拟接口）

```
后端还没开发完
→ 用 FastAPI 写一个假的接口返回
→ 前端可以先对接
```

---

## 操作步骤

### 步骤 1：实现字段格式转换

新建文件 `proxy.py`：

```python
from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import Optional
import requests

app = FastAPI()

# ========== 场景1：字段名转换 ==========

@app.get("/user/{user_id}")
def get_user_transformed(user_id: int):
    """
    调用第三方接口，获取用户数据
    然后转换成我们系统需要的格式
    """
    
    # 模拟：第三方接口返回的数据
    third_party_data = {
        "userName": "张三",
        "UserId": user_id,
        "EmailAddress": "zhang@example.com",
        "RegisterTime": "2024-01-01 10:00:00"
    }
    
    # 转换成我们的格式
    our_format = {
        "username": third_party_data["userName"],
        "user_id": third_party_data["UserId"],
        "email": third_party_data["EmailAddress"],
        "register_time": third_party_data["RegisterTime"]
    }
    
    return our_format


# ========== 场景2：真正的转发（代理） ==========

@app.post("/proxy/{path:path}")
def proxy_request(path: str, params: Optional[str] = Query(None)):
    """
    通用代理接口，把请求转发到 httpbin.org
    """
    # 拼接目标URL
    target_url = f"https://httpbin.org/{path}"
    if params:
        target_url += f"?{params}"
    
    # 实际项目：用 requests 转发
    response = requests.get(target_url)
    
    # 返回目标接口的响应
    return response.json()


# ========== 场景3：聚合多个接口 ==========

@app.get("/dashboard/{user_id}")
def get_user_dashboard(user_id: int):
    """
    聚合接口：一次性返回用户信息和统计数据
    """
    
    # 模拟：分别调用两个接口
    user_info = {
        "user_id": user_id,
        "username": "张三",
        "level": 5
    }
    
    order_count = 10
    total_spent = 5000.0
    
    # 聚合返回
    return {
        "user": user_info,
        "stats": {
            "order_count": order_count,
            "total_spent": total_spent,
            "avg_order_value": total_spent / order_count if order_count > 0 else 0
        }
    }
```

### 步骤 2：启动服务测试

```bash
uvicorn proxy:app --reload --port 8001
```

### 步骤 3：测试字段转换

```python
import requests

# 测试字段转换
response = requests.get("http://127.0.0.1:8001/user/123")
print("原始 → 转换后:")
print(response.json())
```

### 步骤 4：测试聚合接口

```python
response = requests.get("http://127.0.0.1:8001/dashboard/123")
print("聚合接口返回:")
print(response.json())
```

---

## 进阶：完整的网关转发

```python
from fastapi import FastAPI, Request, Header, Query
from typing import Optional
import requests
from copy import deepcopy

app = FastAPI()

class Gateway:
    """简单网关实现"""
    
    def __init__(self):
        self.routes = {
            "/api/users": "https://httpbin.org/get",
            "/api/post": "https://httpbin.org/post",
        }
    
    def forward(self, method: str, path: str, headers: dict, body: dict = None):
        """转发请求"""
        
        if path not in self.routes:
            return {"error": "路由不存在"}, 404
        
        target_url = self.routes[path]
        
        # 复制 headers（可以在这里修改）
        forward_headers = deepcopy(headers)
        # 删除 host 和 content-length（自动设置）
        forward_headers.pop("host", None)
        forward_headers.pop("content-length", None)
        
        # 转发请求
        if method == "GET":
            resp = requests.get(target_url, headers=forward_headers)
        elif method == "POST":
            resp = requests.post(target_url, json=body, headers=forward_headers)
        else:
            return {"error": "不支持的方法"}, 405
        
        return resp.json(), resp.status_code


gateway = Gateway()

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
def forward_request(
    path: str,
    request: Request,
    authorization: Optional[str] = Header(None)
):
    """通用转发"""
    
    # 获取请求头
    headers = dict(request.headers)
    
    # 获取请求体（如果是 POST/PUT）
    body = None
    if request.method in ["POST", "PUT"]:
        try:
            body = await request.json()
        except:
            body = None
    
    result, status_code = gateway.forward(request.method, f"/{path}", headers, body)
    
    return result


# 使用
# POST /api/users → 转发到 → https://httpbin.org/post
```

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| 循环转发 | 转发的目标URL包含自己 | 检查路由配置 |
| 超时 | 目标接口慢 | 加 timeout |
| 跨域问题 | 浏览器限制 | 加 CORS 中间件 |
| Header 丢失 | 没复制 headers | 检查 header 处理 |

---

## 本节小结

```
✅ 字段名转换（userName → username）
✅ 通用代理接口
✅ 聚合多个接口数据
✅ 实现简单网关
✅ 理解「中转层」的概念
```

---

## 下一步

进入 [6_pymysql/6.1_基础查询/README.md](6_pymysql/6.1_基础查询/README.md)

学习直接查数据库，对比接口返回和数据库数据是否一致。
