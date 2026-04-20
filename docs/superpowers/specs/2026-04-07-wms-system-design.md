# WMS 仓库管理系统 —— 从 0 到 1 完整设计文档

> 适用场景：小团队内部使用（10~50人），单仓或多区仓库
> 技术栈：FastAPI（后端）+ Vue.js（前端）+ MySQL（数据库）+ Nginx（部署）
> 读者定位：有业务理解、Python 基础的数据分析师

---

## 目录

1. [系统整体架构](#1-系统整体架构)
2. [业务模块划分](#2-业务模块划分)
3. [数据库设计](#3-数据库设计)
4. [后端结构设计（FastAPI）](#4-后端结构设计fastapi)
5. [前端结构设计（Vue.js）](#5-前端结构设计vuejs)
6. [前后端接口约定](#6-前后端接口约定)
7. [部署架构](#7-部署架构)
8. [开发顺序与里程碑](#8-开发顺序与里程碑)

---

## 1. 系统整体架构

```
用户浏览器
    │  HTTP 请求
    ▼
  Nginx（80端口，统一入口）
    │
    ├── /api/*  → FastAPI（8000端口，Python后端）
    │                  │ SQL
    │                  ▼
    │             MySQL（3306端口）
    │
    └── 其他路径 → Vue.js 静态文件（打包后的 HTML/JS/CSS）
```

**三层职责：**

| 层级 | 技术 | 职责 | 运行位置 |
|------|------|------|---------|
| 前端层 | Vue.js | 页面展示、用户交互、调用接口 | 用户浏览器 |
| 后端层 | FastAPI | 业务逻辑、权限校验、数据处理 | 服务器进程 |
| 数据库层 | MySQL | 持久化存储所有业务数据 | 服务器进程 |

---

## 2. 业务模块划分

### WMS 核心业务流程

```
供应商发货
    │
    ▼
【收货】→ 核对 PO 单，清点数量，打印收货标签
    │
    ▼
【上架】→ 确定库位，扫码入位，更新库存
    │
    ▼
【库存管理】→ 库存查询、库位查询、库龄预警
    │
    ▼
【拣货】→ 根据出库单，按库位路径拣货
    │
    ▼
【出库】→ 复核数量，打包发货，更新库存
    │
    ▼
【盘点】→ 定期盘点，差异处理，数据修正
```

### 系统功能模块

```
WMS 系统
├── 基础数据管理
│   ├── 商品管理（SKU、单位、规格）
│   ├── 供应商管理
│   ├── 库区/库位管理
│   └── 用户与权限管理
│
├── 入库管理
│   ├── 采购入库单（PO）
│   ├── 退货入库
│   └── 入库记录查询
│
├── 库存管理
│   ├── 实时库存查询
│   ├── 库存流水（每次变动记录）
│   ├── 库位库存
│   └── 库龄统计
│
├── 出库管理
│   ├── 销售出库单
│   ├── 调拨出库
│   └── 出库记录查询
│
├── 盘点管理
│   ├── 创建盘点任务
│   ├── 盘点录入
│   └── 盘点差异处理
│
└── 报表中心
    ├── 入出库汇总报表
    ├── 库存快照报表
    └── 商品周转率报表
```

---

## 3. 数据库设计

### 核心表结构

#### 3.1 基础数据表

```sql
-- 商品表
CREATE TABLE goods (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    sku_code    VARCHAR(50) UNIQUE NOT NULL,  -- 商品编码
    name        VARCHAR(200) NOT NULL,         -- 商品名称
    unit        VARCHAR(20),                   -- 单位（个/箱/kg）
    spec        VARCHAR(200),                  -- 规格描述
    category    VARCHAR(100),                  -- 品类
    is_active   TINYINT DEFAULT 1,
    created_at  DATETIME DEFAULT NOW()
);

-- 库位表
CREATE TABLE location (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    code        VARCHAR(50) UNIQUE NOT NULL,   -- 库位编码 如 A-01-01
    zone        VARCHAR(50),                   -- 库区（A区/B区）
    row_no      VARCHAR(10),                   -- 排
    col_no      VARCHAR(10),                   -- 列
    capacity    INT DEFAULT 100,               -- 容量上限
    is_active   TINYINT DEFAULT 1
);

-- 用户表
CREATE TABLE sys_user (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    username    VARCHAR(50) UNIQUE NOT NULL,
    password    VARCHAR(200) NOT NULL,          -- 加密存储
    real_name   VARCHAR(50),
    role        VARCHAR(20),                   -- admin/operator/viewer
    created_at  DATETIME DEFAULT NOW()
);
```

#### 3.2 入库相关表

```sql
-- 入库单（主表）
CREATE TABLE inbound_order (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    order_no    VARCHAR(50) UNIQUE NOT NULL,    -- 入库单号 IN20260407001
    supplier    VARCHAR(200),                   -- 供应商
    status      VARCHAR(20) DEFAULT 'pending',  -- pending/confirmed/done
    remark      VARCHAR(500),
    created_by  INT,                            -- 操作人 → sys_user.id
    created_at  DATETIME DEFAULT NOW(),
    confirmed_at DATETIME
);

-- 入库明细（子表，一单多行商品）
CREATE TABLE inbound_detail (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    order_id    INT NOT NULL,                   -- → inbound_order.id
    goods_id    INT NOT NULL,                   -- → goods.id
    location_id INT,                            -- → location.id
    plan_qty    INT NOT NULL,                   -- 计划数量
    actual_qty  INT,                            -- 实际数量
    created_at  DATETIME DEFAULT NOW()
);
```

#### 3.3 库存表

```sql
-- 库存主表（每个 SKU + 库位 的当前数量）
CREATE TABLE inventory (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    goods_id    INT NOT NULL,                   -- → goods.id
    location_id INT NOT NULL,                   -- → location.id
    qty         INT DEFAULT 0,                  -- 当前库存数量
    updated_at  DATETIME DEFAULT NOW(),
    UNIQUE KEY uk_goods_location (goods_id, location_id)
);

-- 库存流水（每次变动都记录，永不删除）
CREATE TABLE inventory_log (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    goods_id    INT NOT NULL,
    location_id INT NOT NULL,
    change_qty  INT NOT NULL,                   -- 正数=入库，负数=出库
    after_qty   INT NOT NULL,                   -- 变动后数量
    biz_type    VARCHAR(30),                    -- inbound/outbound/check
    biz_id      INT,                            -- 关联业务单ID
    created_by  INT,
    created_at  DATETIME DEFAULT NOW()
);
```

#### 3.4 出库相关表

```sql
-- 出库单
CREATE TABLE outbound_order (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    order_no    VARCHAR(50) UNIQUE NOT NULL,
    customer    VARCHAR(200),
    status      VARCHAR(20) DEFAULT 'pending',  -- pending/picking/done
    remark      VARCHAR(500),
    created_by  INT,
    created_at  DATETIME DEFAULT NOW()
);

-- 出库明细
CREATE TABLE outbound_detail (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    order_id    INT NOT NULL,
    goods_id    INT NOT NULL,
    location_id INT,
    plan_qty    INT NOT NULL,
    actual_qty  INT,
    created_at  DATETIME DEFAULT NOW()
);
```

### 表关系一览

```
sys_user ←── inbound_order ──→ inbound_detail ──→ goods
                                                    │
                                              inventory ──→ location
                                                    │
                                            inventory_log
```

---

## 4. 后端结构设计（FastAPI）

### 项目目录结构

```
wms-backend/
├── main.py                  # 入口文件，启动 FastAPI app
├── requirements.txt         # 依赖包列表
├── config.py                # 配置（数据库连接、密钥等）
│
├── database/
│   ├── connection.py        # 数据库连接池
│   └── models.py            # 数据库表对应的 Python 类
│
├── routers/                 # 路由层：定义接口地址
│   ├── auth.py              # 登录/登出
│   ├── goods.py             # 商品管理接口
│   ├── location.py          # 库位管理接口
│   ├── inbound.py           # 入库接口
│   ├── inventory.py         # 库存接口
│   ├── outbound.py          # 出库接口
│   └── report.py            # 报表接口
│
├── services/                # 服务层：业务逻辑
│   ├── inbound_service.py   # 入库业务逻辑（确认入库时更新库存）
│   ├── outbound_service.py  # 出库业务逻辑
│   └── inventory_service.py # 库存计算逻辑
│
└── schemas/                 # 数据格式定义（接口入参/出参）
    ├── goods_schema.py
    ├── inbound_schema.py
    └── inventory_schema.py
```

### 代码分层的逻辑

```
前端请求
    │
    ▼
routers/（接口层）
  作用：接收请求、校验参数格式、返回响应
  不写业务逻辑
    │
    ▼
services/（业务层）
  作用：写业务逻辑，比如"确认入库"要做哪些事：
    1. 检查库位容量够不够
    2. 更新 inventory 表数量
    3. 写 inventory_log 流水
    4. 更新 inbound_order 状态为 done
    │
    ▼
database/（数据层）
  作用：执行 SQL，读写 MySQL
```

### 核心接口清单

| 模块 | 方法 | 路径 | 功能 |
|------|------|------|------|
| 认证 | POST | /api/auth/login | 登录获取 Token |
| 商品 | GET | /api/goods/list | 商品列表 |
| 商品 | POST | /api/goods/create | 新建商品 |
| 库位 | GET | /api/location/list | 库位列表 |
| 入库 | POST | /api/inbound/create | 创建入库单 |
| 入库 | GET | /api/inbound/list | 入库单列表 |
| 入库 | PUT | /api/inbound/{id}/confirm | 确认入库（触发库存增加）|
| 库存 | GET | /api/inventory/list | 实时库存查询 |
| 库存 | GET | /api/inventory/log | 库存流水查询 |
| 出库 | POST | /api/outbound/create | 创建出库单 |
| 出库 | PUT | /api/outbound/{id}/confirm | 确认出库（触发库存减少）|
| 报表 | GET | /api/report/inbound-summary | 入库汇总报表 |

---

## 5. 前端结构设计（Vue.js）

### 项目目录结构

```
wms-frontend/
├── index.html
├── package.json
├── vite.config.js           # 构建配置（含 API 代理）
│
└── src/
    ├── main.js              # 入口
    ├── App.vue              # 根组件
    │
    ├── router/
    │   └── index.js         # 路由配置（哪个路径对应哪个页面）
    │
    ├── stores/
    │   └── auth.js          # 存储登录状态、Token
    │
    ├── api/                 # 所有接口调用集中在这里
    │   ├── request.js       # axios 封装（统一加 Token、处理错误）
    │   ├── goods.js         # 商品相关接口调用
    │   ├── inbound.js       # 入库相关接口调用
    │   └── inventory.js     # 库存相关接口调用
    │
    └── views/               # 页面组件
        ├── Login.vue        # 登录页
        ├── goods/
        │   ├── GoodsList.vue    # 商品列表页
        │   └── GoodsForm.vue    # 新建/编辑商品
        ├── inbound/
        │   ├── InboundList.vue  # 入库单列表
        │   └── InboundDetail.vue # 入库单详情
        ├── inventory/
        │   └── InventoryList.vue # 库存查询
        └── outbound/
            └── OutboundList.vue  # 出库单列表
```

### 前端一个完整的操作流程（以"查库存"为例）

```
1. 用户点击左侧菜单"库存管理"
        │
        ▼
2. 路由跳转到 /inventory，加载 InventoryList.vue
        │
        ▼
3. 页面加载时自动触发（onMounted）：
   调用 api/inventory.js 里的 getInventoryList()
        │
        ▼
4. request.js 发出 HTTP 请求：
   GET /api/inventory/list
   Header: Authorization: Bearer {Token}
        │
        ▼
5. 收到 JSON 数据，赋值给 inventoryList 变量
        │
        ▼
6. Vue 自动把 inventoryList 渲染成表格
   用户看到库存数据
```

---

## 6. 前后端接口约定

### 统一响应格式

所有接口返回格式一致：

```json
{
  "code": 200,
  "message": "success",
  "data": { ... }
}
```

错误时：

```json
{
  "code": 400,
  "message": "库位容量不足，当前容量 50，需要 80",
  "data": null
}
```

### Token 鉴权流程

```
1. 前端：POST /api/auth/login  发送用户名密码
2. 后端：验证成功 → 生成 JWT Token → 返回给前端
3. 前端：把 Token 存到浏览器 localStorage
4. 前端：之后每个请求 Header 带上 Authorization: Bearer {Token}
5. 后端：收到请求先验证 Token，无效则返回 401
```

---

## 7. 部署架构

### 服务器配置（小团队内用）

```
云服务器：2核4G，50G 硬盘（阿里云/腾讯云入门型，约 80元/月）
操作系统：Ubuntu 22.04
```

### 服务器上运行的进程

```
服务器
├── Nginx（80端口）         # 反向代理，统一入口
│   ├── /api/* → FastAPI
│   └── 其他  → /var/www/wms/（Vue打包后的静态文件）
│
├── uvicorn（8000端口）     # FastAPI 后端进程
│   └── 由 supervisor 管理（崩了自动重启）
│
└── MySQL（3306端口）       # 数据库
    └── 仅允许本机访问，不对外暴露
```

### Nginx 配置示意

```nginx
server {
    listen 80;

    # 前端：所有非 /api 的请求返回 Vue 打包文件
    location / {
        root /var/www/wms;
        try_files $uri $uri/ /index.html;
    }

    # 后端：/api 开头的请求转发给 FastAPI
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
    }
}
```

### 部署步骤

```
Step 1  在云服务器安装：Python3、Node.js、MySQL、Nginx
Step 2  MySQL 建库建表（执行建表 SQL）
Step 3  上传后端代码，pip install 依赖，启动 uvicorn
Step 4  本地 npm run build 打包前端，上传到 /var/www/wms
Step 5  配置 Nginx，reload
Step 6  浏览器访问服务器 IP，验证系统可用
```

---

## 8. 开发顺序与里程碑

### 推荐开发顺序

```
第 1-2 周  【地基】数据库设计 + 建表
            ↓ 产出：建表 SQL 文件，数据库跑通

第 2-4 周  【后端主流程】
            登录鉴权 → 商品/库位基础数据接口 → 入库接口 → 库存接口 → 出库接口
            ↓ 产出：Postman 可以测通所有核心接口

第 4-6 周  【前端页面】（可与后端并行）
            登录页 → 菜单框架 → 商品列表 → 入库单列表+新建 → 库存查询 → 出库单
            ↓ 产出：浏览器可以完整操作入库→库存→出库流程

第 6-7 周  【联调测试】
            前后端合并，走完整业务流程，修 Bug
            ↓ 产出：核心流程无阻断性问题

第 7-8 周  【部署上线】
            配置服务器，部署，内部试用
            ↓ 产出：系统可供真实用户使用

第 8 周后  【迭代】
            根据使用反馈补充报表、盘点、导入导出等功能
```

### 每个阶段的验收标准

| 阶段 | 如何判断做完了 |
|------|--------------|
| 数据库 | 建表 SQL 执行成功，用工具（DataGrip/Navicat）能看到表结构 |
| 后端 | Postman 能走通：登录→创建入库单→确认入库→查库存，数据变化正确 |
| 前端 | 浏览器页面能显示真实数据，表单能提交，无报错 |
| 联调 | 完整走一遍：创建商品→创建入库单→确认入库→查库存→创建出库单→确认出库→库存正确扣减 |
| 上线 | 用手机浏览器通过服务器 IP 能访问并操作 |

---

## 附录：技术选型理由

| 技术 | 选它的理由 |
|------|-----------|
| FastAPI | Python 编写，与数据分析背景契合；自带文档（/docs 页面）；性能好 |
| Vue.js 3 | 新手友好；国内生态丰富；配合 Element Plus 组件库快速出界面 |
| MySQL | 最主流的关系型数据库；资料多；适合结构化业务数据 |
| Nginx | 免费、稳定、配置简单；是国内最主流的 Web 服务器 |
| Element Plus | Vue3 的 UI 组件库，表格、表单、弹窗开箱即用，不用手写样式 |

---

*文档生成日期：2026-04-07*
