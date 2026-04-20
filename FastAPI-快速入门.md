# 5.1 FastAPI 快速入门

## 这是什么

**FastAPI** = Python 的 Web 框架，用来快速写 HTTP 接口。

```
你现在学的：调别人的接口（Postman / requests）
学这个后：写自己的接口
```

---

## 讲解：为什么学 FastAPI

### 现实例子

```
你去餐厅吃饭：
  服务员端盘子 ────▶ 你（客户端）吃

你现在：端盘子给客人吃（调别人的接口）
学 FastAPI：学会做菜（写接口给别人调）
```

### 能干什么

| 场景 | 说明 |
|------|------|
| 自己写接口练手 | 不用等后端开发完 |
| 写中转服务 | A接口 → 转换格式 → B接口 |
| Mock 接口 | 前端没ready时，先mock |
| 理解后端 | 知道接口是怎么写的 |

---

## 操作步骤

### 步骤 1：安装 FastAPI 和 uvicorn

```bash
pip install fastapi uvicorn
```

- `fastapi`：写接口的框架
- `uvicorn`：运行服务的服务器

### 步骤 2：写第一个接口

新建文件 `main.py`：

```python
from fastapi import FastAPI

# 创建应用
app = FastAPI()

# 写一个 GET 接口
@app.get("/")
def read_root():
    return {"message": "你好，这是我的第一个接口"}

# 启动命令：
# uvicorn main:app --reload
```

### 步骤 3：启动服务

```bash
uvicorn main:app --reload
```

看到类似输出：

```
Uvicorn running on http://127.0.0.1:8000
```

### 步骤 4：访问接口

打开浏览器访问：`http://127.0.0.1:8000`

应该看到：`{"message":"你好，这是我的第一个接口"}`

---

## 讲解：FastAPI 基本语法

### 请求方法装饰器

```python
@app.get("/path")      # GET
@app.post("/path")     # POST
@app.put("/path")      # PUT
@app.delete("/path")   # DELETE
```

### 路径参数

```python
# URL: /users/123
@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id}
```

### 查询参数

```python
# URL: /search?name=test&page=1
@app.get("/search")
def search(name: str, page: int = 1):
    return {"name": name, "page": page}
```

### 请求体（POST）

```python
from pydantic import BaseModel

class User(BaseModel):
    username: str
    password: str

@app.post("/users")
def create_user(user: User):
    return {"username": user.username, "created": True}
```

---

## 操作步骤

### 步骤 5：写一个用户管理接口

完整代码 `main.py`：

```python
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI()

# 模拟数据库
users_db = []
user_id_counter = 1

# 请求体模型
class UserCreate(BaseModel):
    username: str
    password: str
    email: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    username: str
    email: Optional[str] = None

# ========== 接口实现 ==========

@app.get("/")
def read_root():
    """根路径"""
    return {"message": "用户管理系统 API", "version": "1.0"}

@app.get("/users", response_model=List[UserResponse])
def list_users():
    """获取所有用户"""
    return [
        UserResponse(id=u["id"], username=u["username"], email=u.get("email"))
        for u in users_db
    ]

@app.post("/users", response_model=UserResponse)
def create_user(user: UserCreate):
    """创建用户"""
    global user_id_counter
    
    new_user = {
        "id": user_id_counter,
        "username": user.username,
        "password": user.password,  # 实际项目要加密！
        "email": user.email
    }
    users_db.append(new_user)
    user_id_counter += 1
    
    return UserResponse(
        id=new_user["id"],
        username=new_user["username"],
        email=new_user.get("email")
    )

@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    """根据ID获取用户"""
    for u in users_db:
        if u["id"] == user_id:
            return UserResponse(
                id=u["id"],
                username=u["username"],
                email=u.get("email")
            )
    return {"error": "用户不存在"}

@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    """删除用户"""
    global users_db
    original_len = len(users_db)
    users_db = [u for u in users_db if u["id"] != user_id]
    
    if len(users_db) < original_len:
        return {"message": f"用户 {user_id} 已删除"}
    return {"error": "用户不存在"}
```

### 步骤 6：测试接口

重新运行：

```bash
uvicorn main:app --reload
```

#### 测试1：创建用户（POST）

```python
import requests

# POST 创建用户
response = requests.post(
    "http://127.0.0.1:8000/users",
    json={
        "username": "test",
        "password": "123456",
        "email": "test@example.com"
    }
)
print("创建用户:", response.json())
```

#### 测试2：获取所有用户（GET）

```python
response = requests.get("http://127.0.0.1:8000/users")
print("所有用户:", response.json())
```

#### 测试3：根据ID获取（GET with path param）

```python
response = requests.get("http://127.0.0.1:8000/users/1")
print("ID=1的用户:", response.json())
```

#### 测试4：删除用户（DELETE）

```python
response = requests.delete("http://127.0.0.1:8000/users/1")
print("删除结果:", response.json())
```

### 步骤 7：查看自动生成的文档

FastAPI 自动生成接口文档！

访问：
- `http://127.0.0.1:8000/docs` - Swagger UI（推荐）
- `http://127.0.0.1:8000/redoc` - ReDoc

打开浏览器看看，可以直接在线测试接口。

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| 8000端口被占用 | 端口被占 | 换个端口 `uvicorn main:app --port 8001` |
| TypeError | 参数类型不对 | 检查 int vs str |
| 404 | 路径写错了 | 检查 `@app.get("/path")` |
| 热更新没生效 | 没加 `--reload` | 重启服务 |

---

## 本节小结

```
✅ 安装 fastapi + uvicorn
✅ @app.get() / @app.post() 定义接口
✅ 路径参数 @app.get("/users/{user_id}")
✅ 查询参数 def search(name: str)
✅ 请求体 class BaseModel + user: User
✅ uvicorn main:app --reload 启动服务
✅ 访问 /docs 查看自动文档
```

---

## 下一步

进入 [5.2_接口转发/README.md](5.2_接口转发/README.md)

学习用 FastAPI 做中转服务，把 A 接口转成 B 接口格式。
