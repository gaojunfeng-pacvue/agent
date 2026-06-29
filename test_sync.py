#!/usr/bin/env python3
"""
测试账号同步功能
"""
from dotenv import load_dotenv
load_dotenv()

# 直接导入并测试
from mcp_service.prod_to_stg import search_account_id, add_account

def test_search():
    email = "neil.dattachowdhury@helium10.com"
    print(f"测试搜索账号: {email}")
    
    try:
        result = search_account_id(email)
        print(f"搜索结果: {result}")
    except Exception as e:
        print(f"搜索失败: {e}")
    
    print("\n测试 add_account 函数:")
    try:
        result = add_account(email)
        print(f"同步结果: {result}")
    except Exception as e:
        print(f"同步失败: {e}")

if __name__ == "__main__":
    test_search()
