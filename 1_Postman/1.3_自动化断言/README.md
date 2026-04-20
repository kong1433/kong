# 1.3 自动化断言

## 这是什么

**断言** = 自动检查「返回结果对不对」，不用人眼看

```
比如：检查状态码是不是 200
✅ 对了 → 显示绿色通过
❌ 错了 → 显示红色失败，并告诉你哪里不对
```

---

## 讲解：为什么需要断言

### 不用断言（痛苦模式）

```
每次调接口都要：
  1. 发请求
  2. 人工看返回
  3. 对比预期
  4. 记录结果

如果有 100 个接口 → 要点 100 次，看 100 次，记 100 次
```

### 用断言（轻松模式）

```
写好断言后：
  1. 点一次"运行全部"
  2. 自动跑所有接口
  3. 自动告诉你哪几个失败
  4. 一目了然
```

---

## Postman Tests 基础语法

### 在哪里写

请求界面的 **Tests** Tab（Send 按钮右边）

### 常用断言代码

#### 1. 断言状态码

```javascript
pm.test("状态码是200", function() {
    pm.response.to.have.status(200);
});
```

#### 2. 断言返回字段存在

```javascript
pm.test("有data字段", function() {
    var jsonData = pm.response.json();
    pm.expect(jsonData).to.have.property('data');
});
```

#### 3. 断言字段值

```javascript
pm.test("code是0", function() {
    var jsonData = pm.response.json();
    pm.expect(jsonData.code).to.eql(0);
});
```

#### 4. 断言包含某段文字

```javascript
pm.test("返回包含success", function() {
    var jsonData = pm.response.json();
    pm.expect(jsonData.message).to.include('success');
});
```

#### 5. 断言数组长度

```javascript
pm.test("返回3条数据", function() {
    var jsonData = pm.response.json();
    pm.expect(jsonData.data).to.have.lengthOf(3);
});
```

---

## 操作步骤

### 步骤 1：写第一个断言

1. **新建请求**：GET `https://httpbin.org/get`
2. 点 **Tests** Tab
3. **输入代码**：

```javascript
pm.test("状态码是200", function() {
    pm.response.to.have.status(200);
});

pm.test("返回是JSON", function() {
    pm.response.to.have.header("content-type", /json/);
});
```

4. 点击 **Send**
5. 看 **Test Results** 区域（响应下方）
   - 应该显示 2 个绿色 ✓

### 步骤 2：断言 JSON 字段

1. **新建请求**：POST `https://httpbin.org/post`
2. **Body (JSON)**：

```json
{
  "name": "张三",
  "age": 25
}
```

3. **Tests**：

```javascript
var jsonData = pm.response.json();

pm.test("状态码200", function() {
    pm.response.to.have.status(200);
});

pm.test("返回包含发送的名字", function() {
    pm.expect(jsonData.json.name).to.eql("张三");
});

pm.test("返回包含发送的年龄", function() {
    pm.expect(jsonData.json.age).to.eql(25);
});
```

4. Send，看 Test Results

### 步骤 3：批量运行（Collection Runner）

到目前为止，你是一个请求一个请求点 Send。

现在学批量跑：

1. 左侧找到你的请求，**右键** → **Run Collection**
2. 或者点击左侧 **Collections** → 右上角 **Run**
3. 选择要跑的请求，打勾
4. 点击 **Run TestEnv**（或你的环境名）
5. 看汇总报告：
   - Passed: 5
   - Failed: 0

### 步骤 4：完整练习 - 模拟用户登录场景

模拟这个流程：
1. 登录 → 返回 token
2. 用 token 查询用户信息

**请求1 - 模拟登录（Tests 里保存 token）**：

```
方法：POST
地址：https://httpbin.org/post
Body：{"username": "test", "password": "123456"}
```

Tests：
```javascript
var jsonData = pm.response.json();

pm.test("登录成功", function() {
    pm.response.to.have.status(200);
});

pm.test("能收到请求体", function() {
    pm.expect(jsonData.json.username).to.eql("test");
});

// 保存 username 到环境变量（后续请求可用）
pm.environment.set("saved_username", jsonData.json.username);
```

**请求2 - 使用保存的值**：

```
方法：GET
地址：https://httpbin.org/anything
Headers：
  X-User: {{saved_username}}
```

Tests：
```javascript
pm.test("带上了保存的用户名", function() {
    var jsonData = pm.response.json();
    pm.expect(jsonData.headers["X-User"]).to.eql("test");
});
```

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| Tests 里变量报错 | 用了中文变量名 | 用英文 |
| json() 报错 | 返回不是 JSON | 先看 Body 格式 |
| 断言一直失败 | 预期值写错了 | 确认接口真实返回 |

---

## 本节小结

```
✅ 会写基本断言（状态码、字段、值）
✅ 知道 var jsonData = pm.response.json() 是干啥的
✅ 会用 Collection Runner 批量跑
✅ 知道 pm.environment.set() 可以保存变量
```

---

## 下一步

恭喜你 Postman 部分学完了！

```
Postman 学习路径：
  ✅ 1.1 基础调试 - 会发请求
  ✅ 1.2 环境变量与Token - 会管理Token
  ✅ 1.3 自动化断言 - 会批量验证

接下来进入：2_requests（用代码调接口）
```
