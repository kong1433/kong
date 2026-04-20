# 1.2 环境变量与 Token 管理

## 这是什么

**环境变量** = 用一个"变量名"代替"具体值"，方便切换环境

**Token** = 接口的"门禁卡"，证明你登录过了

---

## 讲解：为什么要用环境变量

### 现实例子

```
你公司有三个环境：
  开发环境（dev）    →  http://dev-api.example.com
  测试环境（test）   →  http://test-api.example.com
  生产环境（prod）  →  http://api.example.com

如果你有 50 个接口请求...
  ❌ 每次切换环境要改 50 个 URL
  ✅ 用变量 {{base_url}} 只需要改一处
```

### 现实映射

```
想象你去住酒店：
  前台给你房卡  ───────────  登录成功
  房卡打开房间  ───────────  Token 打开接口权限
  房卡过期/消磁 ───────────  Token 过期/无效
  找前台换卡    ───────────  刷新 Token
```

### Token 长什么样

登录接口成功后，通常返回：

```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "expires_in": 7200
  }
}
```

- `token`：很长的一串字符，这就是你的"门禁卡"
- `expires_in`：7200 秒 = 2 小时，过期后要用 refresh_token 换新的

### Token 怎么带

在请求的 Header 里加一行：

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

格式：`Bearer ` + 空格 + 你的 token

---

## 操作步骤

### 步骤 1：创建环境

1. Postman 右上角找到 **⚙️ 齿轮图标**（Environment）
2. 点击 **Add** 创建新环境
3. **环境名称**输入：`TestEnv`
4. 表格里添加变量：

| 变量名 | Initial Value | Current Value | 说明 |
|--------|---------------|---------------|------|
| `base_url` | `https://httpbin.org` | `https://httpbin.org` | 接口地址 |
| `my_token` | `test-token-123` | `test-token-123` | 登录Token |

5. 点击 **Save**

### 步骤 2：切换环境

1. 右上角 **"No Environment"** 下拉框
2. 选择你刚创建的 `TestEnv`
3. 确认变成了 `TestEnv`

### 步骤 3：在请求里用变量

1. **新建请求**：方法 `GET`，地址 `{{base_url}}/get`
2. 点击 Send
3. 应该正常返回，说明变量被替换了

### 步骤 4：切换环境测试

1. 右上角切换环境为 **No Environment**
2. 再点 Send
3. 会报错（因为没有 base_url）
4. 再切回 `TestEnv`，恢复正常

### 步骤 5：带 Token 发请求

1. **新建请求**：方法 `GET`，地址 `{{base_url}}/headers`
2. **Headers Tab**：
   - Key：`Authorization`
   - Value：`Bearer {{my_token}}`
3. 点击 Send
4. 看返回的 headers，应该有 `authorization: Bearer test-token-123`

### 步骤 6：模拟登录流程

实际上，你需要先"登录"拿 Token，再用 Token 调其他接口。

**请求1 - 登录**：
```
方法：POST
地址：{{base_url}}/post
Body (JSON)：
{
  "username": "admin",
  "password": "admin123"
}
```

**请求2 - 查数据（带Token）**：
```
方法：GET
地址：{{base_url}}/get
Headers：
  Authorization: Bearer {{my_token}}
```

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| 401 Unauthorized | Token 没带/带错了/过期了 | 检查 Authorization header |
| 403 Forbidden | Token 对但没权限 | 问后端要对应权限 |
| 变量没替换 | 没选环境 / 变量名写错 | 确认右上角选了环境 |
| Token 太长 | 正常现象 | JWT 就是很长 |

---

## 本节小结

```
✅ 知道怎么创建和切换环境
✅ 知道怎么用 {{变量名}} 代替硬编码
✅ 知道 Token 是什么
✅ 知道怎么带 Token 发请求（Authorization header）
✅ 知道 401 = Token 问题
```

---

## 下一步

进入 [1.3_自动化断言/README.md](1.3_自动化断言/README.md)

学习写自动化测试脚本，批量验证接口是否正常，不用每次手动看返回。
