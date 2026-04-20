# 6.1 pymysql 基础查询

## 这是什么

**pymysql** = Python 操作 MySQL 数据库的库

```
接口返回数据 ◀─── 数据库存数据
     ↓
对比一下，看看对不对
```

---

## 讲解：数据库是什么

### 现实例子

```
Excel 表格  ←→  数据库的表（Table）
Excel 文件  ←→  数据库（Database/Schema）
Excel 里的格子 ←→ 数据库的单元格

数据库 = 专门存数据的东西
  ✅ 支持海量数据
  ✅ 支持很多人同时访问
  ✅ 支持复杂查询
```

### 数据库基本概念

| 概念 | 说明 | 类比 |
|------|------|------|
| Database | 数据库 | Excel 文件 |
| Table | 表 | Excel 里的一个 sheet |
| Row | 行（记录） | 一行数据 |
| Column | 列（字段） | 一列属性 |
| SQL | 查询语言 | 用来操作的命令 |

---

## 讲解：SQL 基础

### 增删改查（CRUD）

| 操作 | SQL | 说明 |
|------|-----|------|
| 查（Read） | SELECT | 最常用 |
| 增（Create） | INSERT | 新增数据 |
| 改（Update） | UPDATE | 修改数据 |
| 删（Delete） | DELETE | 删除数据 |

### 常用查询

```sql
-- 查所有
SELECT * FROM users;

-- 查指定字段
SELECT username, email FROM users;

-- 条件查询
SELECT * FROM users WHERE id = 1;

-- 模糊查询
SELECT * FROM users WHERE username LIKE '%test%';

-- 排序
SELECT * FROM users ORDER BY created_at DESC;

-- 限制条数
SELECT * FROM users LIMIT 10;

-- 统计数量
SELECT COUNT(*) FROM users;
```

---

## 操作步骤

### 步骤 1：安装 pymysql

```bash
pip install pymysql
```

### 步骤 2：连接数据库

```python
import pymysql

# 连接配置
config = {
    "host": "localhost",      # 数据库地址
    "port": 3306,             # 端口
    "user": "root",           # 用户名
    "password": "your_password",  # 密码
    "database": "test_db",    # 数据库名
    "charset": "utf8mb4"      # 字符集
}

# 连接
connection = pymysql.connect(**config)

print("连接成功！")
connection.close()
```

### 步骤 3：查询数据

```python
import pymysql

connection = pymysql.connect(
    host="localhost",
    port=3306,
    user="root",
    password="your_password",
    database="test_db",
    charset="utf8mb4"
)

try:
    with connection.cursor(pymysql.cursors.DictCursor) as cursor:
        # 执行 SQL
        sql = "SELECT * FROM users LIMIT 5"
        cursor.execute(sql)
        
        # 获取所有结果
        results = cursor.fetchall()
        
        for row in results:
            print(row)
finally:
    connection.close()
```

### 步骤 4：条件查询

```python
import pymysql

connection = pymysql.connect(
    host="localhost",
    port=3306,
    user="root",
    password="your_password",
    database="test_db",
    charset="utf8mb4"
)

try:
    with connection.cursor(pymysql.cursors.DictCursor) as cursor:
        # 根据ID查询
        sql = "SELECT * FROM users WHERE id = %s"
        cursor.execute(sql, (1,))  # 参数用元组传
        user = cursor.fetchone()
        print("ID=1的用户:", user)
        
        # 模糊查询用户名
        sql = "SELECT * FROM users WHERE username LIKE %s"
        cursor.execute(sql, ('%test%',))
        users = cursor.fetchall()
        print("包含test的用户:", users)
        
        # 多条件
        sql = "SELECT * FROM users WHERE status = %s AND level >= %s"
        cursor.execute(sql, ('active', 5))
        users = cursor.fetchall()
        print("活跃且等级>=5的用户:", users)
finally:
    connection.close()
```

### 步骤 5：封装查询工具

```python
import pymysql
from typing import List, Dict, Optional

class Database:
    """数据库操作工具类"""

    def __init__(self, config: dict):
        self.config = config
        self.connection = None

    def connect(self):
        """建立连接"""
        self.connection = pymysql.connect(**self.config)

    def close(self):
        """关闭连接"""
        if self.connection:
            self.connection.close()

    def query_one(self, sql: str, params: tuple = None) -> Optional[Dict]:
        """查询一条"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(sql, params)
                return cursor.fetchone()
        except Exception as e:
            print(f"查询错误: {e}")
            return None

    def query_all(self, sql: str, params: tuple = None) -> List[Dict]:
        """查询全部"""
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(sql, params)
                return cursor.fetchall()
        except Exception as e:
            print(f"查询错误: {e}")
            return []

    def execute(self, sql: str, params: tuple = None) -> int:
        """执行增删改，返回影响行数"""
        try:
            with self.connection.cursor() as cursor:
                result = cursor.execute(sql, params)
                self.connection.commit()
                return result
        except Exception as e:
            self.connection.rollback()
            print(f"执行错误: {e}")
            return 0


# 使用
db = Database({
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "your_password",
    "database": "test_db",
    "charset": "utf8mb4"
})

db.connect()

# 查询
user = db.query_one("SELECT * FROM users WHERE id = %s", (1,))
print("查询结果:", user)

users = db.query_all("SELECT * FROM users WHERE status = %s", ("active",))
print(f"活跃用户数: {len(users)}")

db.close()
```

---

## 练习：模拟查询场景

如果没有真实的 MySQL 数据库，可以用 SQLite 练手（Python 自带）：

```python
import sqlite3

# 创建内存数据库（不用安装MySQL）
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

# 创建表
cursor.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT,
    email TEXT,
    status TEXT,
    level INTEGER
)
""")

# 插入测试数据
users = [
    (1, "张三", "zhang@example.com", "active", 5),
    (2, "李四", "li@example.com", "active", 3),
    (3, "王五", "wang@example.com", "inactive", 1),
]
cursor.executemany("INSERT INTO users VALUES (?, ?, ?, ?, ?)", users)
conn.commit()

# 查询
cursor.execute("SELECT * FROM users WHERE status = 'active'")
print("活跃用户:")
for row in cursor.fetchall():
    print(row)

conn.close()
```

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| 1045 Access Denied | 密码错误 | 检查密码 |
| 2003 Can't connect | MySQL没启动/地址错 | 检查 host/port |
| 1049 Unknown database | 库名不存在 | 检查 database |
| 1064 SQL语法错误 | SQL写错了 | 检查语法 |
| 编码乱码 | 字符集不对 | charset='utf8mb4' |

---

## 本节小结

```
✅ 安装 pymysql
✅ pymysql.connect() 连接数据库
✅ cursor.execute(sql) 执行 SQL
✅ cursor.fetchone() 取一条
✅ cursor.fetchall() 取全部
✅ 用 %s 传参数防注入
✅ 封装 Database 工具类
```

---

## 下一步

进入 [6.2_接口数据库对比/README.md](6.2_接口数据库对比/README.md)

学习把接口返回的数据和数据库数据对比，验证数据一致性。
