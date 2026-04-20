# 6.2 接口与数据库对比

## 这是什么

把「接口返回的数据」和「数据库查到的数据」对比，验证一致性。

---

## 讲解：为什么需要对比

### 场景

```
后端说："用户数据已经修改了"
你调接口 → 返回了修改后的数据
→ 但数据库里真的改了吗？

→ 对比接口返回值和数据库值，一目了然
```

### 解决的问题

| 问题 | 对比能发现 |
|------|-----------|
| 接口说成功但没存 | 接口返回 OK，数据库没有 |
| 字段值不一致 | 接口返回"张三"，数据库是"李四" |
| 缓存问题 | 接口返回旧数据 |
| 后端没改对 | 改的是 A 字段，实际改了 B |

---

## 讲解：对比思路

```
┌─────────────────────────────────────────────────────────────┐
│                        对比流程                               │
│                                                             │
│   接口请求 ──▶ 获取返回值 ──▶ 从数据库查同一条数据             │
│       │                         │                            │
│       └────────┬────────────────┘                            │
│                ▼                                              │
│         比对关键字段                                           │
│                │                                              │
│         ┌──────┴──────┐                                       │
│         ▼             ▼                                      │
│       一致          不一致                                    │
│         │             │                                      │
│         ▼             ▼                                      │
│      验证通过      记录差异，报告问题                          │
└─────────────────────────────────────────────────────────────┘
```

---

## 操作步骤

### 步骤 1：模拟一个完整场景

场景：用户修改昵称，检查接口返回和数据库是否一致

```python
import sqlite3

# 用 SQLite 模拟数据库
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

# 创建用户表
cursor.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT,
    nickname TEXT,
    email TEXT,
    updated_at TEXT
)
""")

# 初始数据
cursor.execute("INSERT INTO users VALUES (1, 'test', '旧昵称', 'test@example.com', '2024-01-01')")
conn.commit()

print("=== 数据库原始数据 ===")
cursor.execute("SELECT * FROM users WHERE id = 1")
print(cursor.fetchone())
```

### 步骤 2：模拟修改后的数据

```python
# 模拟：接口调用后，用户昵称被修改了
new_nickname = "新昵称"
cursor.execute("UPDATE users SET nickname = ?, updated_at = '2024-06-01' WHERE id = 1", (new_nickname,))
conn.commit()

# 模拟：接口返回的数据
api_response = {
    "id": 1,
    "username": "test",
    "nickname": "新昵称",
    "email": "test@example.com"
}

print("=== 接口返回数据 ===")
print(api_response)

print("=== 数据库最新数据 ===")
cursor.execute("SELECT * FROM users WHERE id = 1")
print(cursor.fetchone())
```

### 步骤 3：自动对比

```python
def compare_api_and_db(api_data: dict, db_data: dict, keys: list):
    """
    对比接口返回和数据库数据
    
    :param api_data: 接口返回的字典
    :param db_data: 数据库返回的字典
    :param keys: 需要对比的字段列表
    :return: 差异列表
    """
    differences = []
    
    for key in keys:
        api_value = api_data.get(key)
        db_value = db_data.get(key)
        
        if api_value != db_value:
            differences.append({
                "field": key,
                "api_value": api_value,
                "db_value": db_value
            })
    
    return differences


# 执行对比
cursor.execute("SELECT id, username, nickname, email FROM users WHERE id = 1")
db_row = cursor.fetchone()
db_data = {
    "id": db_row[0],
    "username": db_row[1],
    "nickname": db_row[2],
    "email": db_row[3]
}

# 对比的字段
compare_keys = ["nickname", "email"]

diffs = compare_api_and_db(api_response, db_data, compare_keys)

print("=== 对比结果 ===")
if diffs:
    print("发现差异:")
    for d in diffs:
        print(f"  字段 {d['field']}: 接口={d['api_value']}, 数据库={d['db_value']}")
else:
    print("数据一致 ✓")
```

### 步骤 4：封装对比工具

```python
class ApiDbComparator:
    """接口与数据库对比工具"""

    def __init__(self):
        self.diffs = []

    def reset(self):
        """重置差异记录"""
        self.diffs = []

    def add_diff(self, field: str, api_value, db_value):
        """记录一个差异"""
        self.diffs.append({
            "field": field,
            "api_value": api_value,
            "db_value": db_value
        })

    def compare(self, api_data: dict, db_data: dict, fields: list):
        """对比多个字段"""
        for field in fields:
            api_val = api_data.get(field)
            db_val = db_data.get(field)
            
            if api_val != db_val:
                self.add_diff(field, api_val, db_val)

    def compare_nested(self, api_data: dict, db_data: dict, mapping: dict):
        """
        对比嵌套数据
        mapping: {"api字段": "db字段"}
        """
        for api_field, db_field in mapping.items():
            api_val = api_data.get(api_field)
            db_val = db_data.get(db_field)
            
            if api_val != db_val:
                self.add_diff(f"{api_field} <-> {db_field}", api_val, db_val)

    def is_consistent(self) -> bool:
        """是否一致"""
        return len(self.diffs) == 0

    def get_report(self) -> str:
        """生成报告"""
        if self.is_consistent():
            return "✓ 接口与数据库数据一致"
        
        report = f"✗ 发现 {len(self.diffs)} 个差异:\n"
        for i, d in enumerate(self.diffs, 1):
            report += f"  {i}. 字段 {d['field']}:\n"
            report += f"       接口值: {d['api_value']}\n"
            report += f"       数据库值: {d['db_value']}\n"
        return report


# 使用
comparator = ApiDbComparator()

# 对比
comparator.compare(api_response, db_data, ["nickname", "email"])

print(comparator.get_report())
```

### 步骤 5：完整练习：验证用户注册

```python
def test_user_registration():
    """
    测试场景：用户注册后，验证数据是否正确存入数据库
    """
    import sqlite3
    
    # 1. 模拟数据库
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
            password TEXT,
            email TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    
    # 2. 模拟注册接口返回
    register_response = {
        "code": 200,
        "message": "注册成功",
        "data": {
            "user_id": 1,
            "username": "newuser",
            "email": "new@example.com"
        }
    }
    
    # 3. 模拟数据库插入
    cursor.execute(
        "INSERT INTO users (id, username, email) VALUES (1, 'newuser', 'new@example.com')"
    )
    conn.commit()
    
    # 4. 从数据库查询
    cursor.execute("SELECT id, username, email FROM users WHERE username = 'newuser'")
    db_user = cursor.fetchone()
    db_data = {
        "user_id": db_user[0],
        "username": db_user[1],
        "email": db_user[2]
    }
    
    # 5. 对比
    comparator = ApiDbComparator()
    api_data = register_response["data"]
    
    comparator.compare(api_data, db_data, ["user_id", "username", "email"])
    
    print("=== 注册验证测试 ===")
    print(comparator.get_report())
    
    conn.close()
    return comparator.is_consistent()


# 运行测试
test_user_registration()
```

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| 字段名不一样 | 接口用下划线，数据库用驼峰 | 用 mapping 映射 |
| 类型不一样 | int vs str | 转换类型再比 |
| 时间不一致 | 时区问题 | 统一时区 |
| 查不到数据 | ID 变了 | 确认查的是同一条 |

---

## 本节小结

```
✅ compare() 对比多个字段
✅ compare_nested() 对比嵌套字段（带映射）
✅ mapping 处理字段名不一致
✅ 生成对比报告
✅ 完整测试：注册、修改等场景
```

---

## 项目总结

恭喜！你已经学完了所有模块。

现在你会的：

```
✅ Postman         手动调接口、批量测试
✅ requests        用代码调接口、批量脚本
✅ JWT Token       理解认证、自动续期
✅ 字段校验        JSON解析、字段对比
✅ FastAPI         写接口、做中转
✅ pymysql         查数据库、对照验证
```

这些技能组合起来，就是一个完整的「接口测试工程师」的核心能力。

---

## 后续提升建议

| 方向 | 学习内容 |
|------|---------|
| 自动化测试 | pytest + requests 写完整测试用例 |
| CI/CD | GitHub Actions / Jenkins 定时跑测试 |
| 接口管理 | 搭一个 Swagger 文档管理平台 |
| 数据库 | 深入学习 SQL、优化查询 |
| 性能测试 | locust / JMeter 做压力测试 |
