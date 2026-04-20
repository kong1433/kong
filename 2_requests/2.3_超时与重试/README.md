# 2.3 超时与重试

## 这是什么

**超时** = 请求等太久就不等了，直接报错

**重试** = 请求失败了自动再试几次

---

## 讲解：为什么需要处理超时

### 现实例子

```
你去奶茶店点单：
  ✅ 正常：30秒拿到奶茶
  ⏱️  超时：等了5分钟还没好 → 你不等了，直接走（超时）
  
网络请求也一样：
  ✅ 正常：几百毫秒返回
  ⏱️  超时：等了30秒还没返回 → 程序不等了，报错
```

### 超时的常见场景

| 场景 | 后果 | 解决 |
|------|------|------|
| 服务器太忙 | 请求排队，慢 | 重试 |
| 网络抖动 | 一时连不上 | 重试 |
| 服务器挂了 | 完全无响应 | 超时报错 |
| 接口真的慢 | 正常处理中 | 加长超时时间 |

---

## 操作步骤

### 步骤 1：设置超时

```python
import requests

# 单次请求超时（秒）
response = requests.get(
    "https://httpbin.org/delay/2",  # 这个接口会延迟2秒
    timeout=5  # 等5秒还没返回就报错
)

print(response.json())
```

**测试超时**：

```python
import requests

# 设置1秒超时
try:
    response = requests.get(
        "https://httpbin.org/delay/5",  # 延迟5秒
        timeout=2  # 只等2秒
    )
except requests.exceptions.Timeout:
    print("请求超时了！")
```

### 步骤 2：分别设置连接超时和读取超时

```python
import requests

# timeout=(连接超时, 读取超时)
# 连接超时：建立连接等多久
# 读取超时：连接成功后等数据多久

response = requests.get(
    "https://httpbin.org/get",
    timeout=(3, 10)  # 连接3秒超时，读取10秒超时
)
```

### 步骤 3：封装带超时的请求

```python
import requests

def safe_get(url, timeout=10, **kwargs):
    """安全的GET请求，自动处理超时"""
    try:
        response = requests.get(url, timeout=timeout, **kwargs)
        response.raise_for_status()  # 状态码不是2xx就报错
        return response.json()
    except requests.exceptions.Timeout:
        print(f"超时：{url}")
        return None
    except requests.exceptions.ConnectionError:
        print(f"连接失败：{url}")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"HTTP错误：{e}")
        return None

# 使用
result = safe_get("https://httpbin.org/get")
print(result)
```

### 步骤 4：自动重试机制

安装重试库：

```bash
pip install requests retry
```

使用 retry 装饰器：

```python
import requests
from retry import retry

@retry(exceptions=requests.exceptions.ConnectionError, tries=3, delay=2)
def get_with_retry(url):
    """失败重试3次，每次间隔2秒"""
    print(f"正在请求：{url}")
    return requests.get(url).json()

# 测试（httpbin.org 有时会连接失败，可以重试）
result = get_with_retry("https://httpbin.org/get")
print(result)
```

### 步骤 5：封装完整版请求工具

```python
import requests
from retry import retry

class RobustClient:
    """带超时和重试的请求客户端"""

    def __init__(self, base_url, timeout=10):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()

    @retry(exceptions=requests.exceptions.ConnectionError, tries=3, delay=1)
    def get(self, path, **kwargs):
        url = f"{self.base_url}{path}"
        return self.session.get(url, timeout=self.timeout, **kwargs)

    @retry(exceptions=requests.exceptions.ConnectionError, tries=3, delay=1)
    def post(self, path, **kwargs):
        url = f"{self.base_url}{path}"
        return self.session.post(url, timeout=self.timeout, **kwargs)


# 使用
client = RobustClient("https://httpbin.org", timeout=5)

resp = client.get("/get")
print(resp.json())

resp = client.post("/post", json={"name": "test"})
print(resp.json())
```

---

## 常见坑

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| 程序卡住不动 | 没设置超时 | 加上 timeout |
| 重试次数太多 | 网络一直不稳定 | 限制 tries=3 |
| 永久卡死 | 死循环重试 | 加上 max_delay |
| 报 ReadTimeout | 读取数据太慢 | 加大读取超时 |

---

## 本节小结

```
✅ requests.get(url, timeout=10) 设置超时
✅ timeout=(连接超时, 读取超时) 分别设置
✅ try/except 处理超时异常
✅ 用 @retry 装饰器实现自动重试
✅ 封装 RobustClient 工具类
```

---

## 下一步

进入 [3_JWT鉴权/3.1_Token基础/README.md](3_JWT鉴权/3.1_Token基础/README.md)
