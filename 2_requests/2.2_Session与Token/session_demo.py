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