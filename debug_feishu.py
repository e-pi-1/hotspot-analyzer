#!/usr/bin/env python3
"""
飞书推送调试脚本
"""
import os
import sys
import requests
from datetime import datetime

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_feishu_api():
    """直接测试飞书API"""
    print("🔍 飞书API调试测试")
    print("=" * 50)
    
    # 从环境变量读取配置
    app_id = "cli_a920cba4773a5bde"
    app_secret = "23EyR0bMIBsQUPxZ0bCwVeca1LGN65k5"
    chat_id = "oc_371efd8ca611c0dc1c9c925ebc224f7a"
    
    print(f"App ID: {app_id}")
    print(f"Chat ID: {chat_id}")
    print()
    
    # 1. 获取 tenant_access_token
    print("1️⃣ 获取访问令牌...")
    token_url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    token_payload = {
        "app_id": app_id,
        "app_secret": app_secret
    }
    
    try:
        token_response = requests.post(token_url, json=token_payload, timeout=10)
        token_response.raise_for_status()
        token_data = token_response.json()
        
        if token_data.get("code") == 0:
            access_token = token_data["tenant_access_token"]
            print(f"✅ 令牌获取成功 (长度: {len(access_token)})")
            print(f"✅ 有效期: {token_data.get('expire', 'N/A')} 秒")
        else:
            print(f"❌ 令牌获取失败: {token_data}")
            return False
    except Exception as e:
        print(f"❌ 令牌获取异常: {e}")
        return False
    
    print()
    
    # 2. 发送测试消息
    print("2️⃣ 发送测试消息...")
    message_url = "https://open.feishu.cn/open-apis/im/v1/messages"
    message_params = {"receive_id_type": "chat_id"}
    message_headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    message_payload = {
        "receive_id": chat_id,
        "msg_type": "text",
        "content": {"text": f"🔧 调试测试消息 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"}
    }
    
    try:
        message_response = requests.post(
            message_url, 
            headers=message_headers, 
            json=message_payload, 
            params=message_params,
            timeout=10
        )
        print(f"响应状态码: {message_response.status_code}")
        print(f"响应内容: {message_response.text}")
        
        if message_response.status_code == 200:
            message_data = message_response.json()
            if message_data.get("code") == 0:
                print("✅ 消息发送成功!")
                return True
            else:
                print(f"❌ 消息发送失败: {message_data}")
                return False
        else:
            print(f"❌ HTTP错误: {message_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 消息发送异常: {e}")
        return False

if __name__ == "__main__":
    success = test_feishu_api()
    print()
    print("=" * 50)
    if success:
        print("🎉 飞书推送测试成功!")
    else:
        print("💥 飞书推送测试失败!")
        print("\n常见问题排查:")
        print("1. 确认机器人已添加到群聊")
        print("2. 检查应用权限是否包含 im:message")
        print("3. 确认群聊ID是否正确")
        print("4. 检查群聊是否允许机器人发消息")