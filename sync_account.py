#!/usr/bin/env python3
"""
同步账号脚本
使用 MCP 服务同步生产环境账号到测试环境
"""
from dotenv import load_dotenv
from mcp_service.prod_to_stg import add_account

# 加载环境变量
load_dotenv()

def main():
    email = "junfeng.gao@pacvue"
    print(f"开始同步账号: {email}")
    
    result = add_account(email)
    print(result)

if __name__ == "__main__":
    main()
