#!/usr/bin/env python3
"""
正确的飞书推送测试
"""
import json
import requests
from datetime import datetime

# 配置
APP_ID = "cli_a920cba4773a5bde"
APP_SECRET = "23EyR0bMIBsQUPxZ0bCwVeca1LGN65k5"
CHAT_ID = "oc_371efd8ca611c0dc1c9c925ebc224f7a"

def get_access_token():
    """获取访问令牌"""
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    payload = {"app_id": APP_ID, "app_secret": APP_SECRET}
    
    response = requests.post(url, json=payload)
    data = response.json()
    
    if data.get("code") == 0:
        return data["tenant_access_token"]
    else:
        raise Exception(f"获取令牌失败: {data}")

def send_text_message(token, chat_id, text):
    """发送文本消息"""
    url = "https://open.feishu.cn/open-apis/im/v1/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 注意：content 必须是字符串化的 JSON
    content = json.dumps({"text": text})
    
    payload = {
        "receive_id": chat_id,
        "msg_type": "text",
        "content": content
    }
    
    params = {"receive_id_type": "chat_id"}
    
    response = requests.post(url, headers=headers, json=payload, params=params)
    return response

def main():
    print("🔍 正确的飞书API测试")
    print("=" * 50)
    
    try:
        # 1. 获取令牌
        print("1️⃣ 获取访问令牌...")
        token = get_access_token()
        print(f"✅ 令牌获取成功")
        
        # 2. 发送消息
        print("2️⃣ 发送测试消息...")
        test_text = f"✅ 热点分析系统测试消息 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        response = send_text_message(token, CHAT_ID, test_text)
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 0:
                print("✅ 飞书推送测试成功！")
                return True
            else:
                print(f"❌ API错误: {data}")
        else:
            print(f"❌ HTTP错误: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    
    return False

if __name__ == "__main__":
    main()