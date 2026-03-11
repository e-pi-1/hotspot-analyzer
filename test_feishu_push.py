#!/usr/bin/env python3
"""
飞书推送测试脚本
"""
import sys
import os
from datetime import datetime

# 添加项目根目录到路径
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT_DIR)

from src.pusher.feishu import FeishuPusher


def test_feishu_connection():
    """测试飞书连接"""
    print("🚀 测试飞书推送功能...")
    
    pusher = FeishuPusher()
    
    # 检查配置
    if not pusher.app_id or pusher.app_id == "cli_xxx":
        print("❌ 飞书配置未设置！")
        print("请检查 .env 文件中的 FEISHU_APP_ID 和 FEISHU_APP_SECRET")
        return False
    
    if not pusher.chat_id or pusher.chat_id == "oc_xxx":
        print("❌ 飞书群聊ID未设置！")
        print("请检查 .env 文件中的 FEISHU_CHAT_ID")
        return False
    
    print(f"✅ 配置检查通过")
    print(f"   App ID: {pusher.app_id}")
    print(f"   Chat ID: {pusher.chat_id}")
    
    try:
        # 测试连接
        print("\n📡 正在测试飞书连接...")
        success = pusher.test_connection()
        
        if success:
            print("✅ 飞书推送测试成功！")
            print("   你已经在指定的群聊中收到了测试消息。")
            return True
        else:
            print("❌ 飞书推送测试失败！")
            print("   请检查：")
            print("   1. App ID 和 App Secret 是否正确")
            print("   2. 机器人是否已添加到群聊")
            print("   3. 应用权限是否已配置")
            return False
            
    except Exception as e:
        print(f"❌ 测试过程中发生异常：{e}")
        return False


def test_hotspot_report():
    """测试热点简报推送"""
    print("\n📊 测试热点简报推送...")
    
    pusher = FeishuPusher()
    
    # 模拟热点数据
    mock_ranking = {
        "military": [
            {"article": {"title": "新型武器装备亮相演习"}, "hotspot_score": 85.5},
            {"article": {"title": "国防部召开新闻发布会"}, "hotspot_score": 72.3},
            {"article": {"title": "国际军事合作取得新进展"}, "hotspot_score": 68.1}
        ],
        "finance": [
            {"article": {"title": "股市今日大涨"}, "hotspot_score": 92.7},
            {"article": {"title": "央行发布新政策"}, "hotspot_score": 88.4},
            {"article": {"title": "数字货币试点扩大"}, "hotspot_score": 76.2}
        ]
    }
    
    try:
        success = pusher.send_hotspot_report(mock_ranking)
        if success:
            print("✅ 热点简报推送成功！")
            return True
        else:
            print("❌ 热点简报推送失败！")
            return False
    except Exception as e:
        print(f"❌ 热点简报推送异常：{e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("🔥 热点分析系统 - 飞书推送测试")
    print("=" * 50)
    
    # 测试基本连接
    connection_success = test_feishu_connection()
    
    if connection_success:
        # 测试热点简报
        report_success = test_hotspot_report()
        
        if report_success:
            print("\n🎉 所有测试通过！飞书推送功能正常工作。")
        else:
            print("\n⚠️  基本连接成功，但热点简报推送有问题。")
    else:
        print("\n❌ 飞书推送功能需要修复配置问题。")
    
    print("\n💡 提示：")
    print("   - 如果收到测试消息，请确认内容显示正常")
    print("   - 检查群聊中机器人的消息权限")
    print("   - 查看 logs/ 目录下的日志文件获取详细信息")