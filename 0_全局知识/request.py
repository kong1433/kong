import requests
login_data = {

    "username": "admin",
    "password": "admin123"
}

response = requests.post(
    "https://httpbin.org/post",
    json=login_data
)

print("=== 登录响应 ===")
print("状态码:", response.status_code)
print("返回数据:", response.json())