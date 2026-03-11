#!/usr/bin/env python3
"""
测试向个人 open_id 发送飞书消息
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.pusher.feishu import FeishuPusher


def test_personal_feishu():
    """测试个人飞书推送"""
    print("🔍 测试向个人 open_id 发送飞书消息")
    print("=" * 50)
    
    try:
        pusher = FeishuPusher()
        success = pusher.test_connection()
        
        if success:
            print("✅ 飞书个人推送测试成功！")
            print("   请检查你的飞书私聊是否收到测试消息")
        else:
            print("❌ 飞书个人推送测试失败！")
            print("   请检查配置和网络连接")
            
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_personal_feishu()