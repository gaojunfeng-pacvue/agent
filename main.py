


# agent/main.py
import os
from dotenv import load_dotenv

from mcp_service.prod_to_stg import run_mcp
from etl.utils import execute_snowflake_sql, delete_s3_dir
from etl import delete_data_from_snowflake

from mcp_service.prod_to_stg import add_account
# 从.env文件加载环境变量
load_dotenv()

def main():
    delete_data_from_snowflake.delete_from_add_snowflake('sandbox_db','pacvue_qa_env_data_sync_config', '''DATABASE_NAME='h10_main' ''',"2006981443,1544180185,1544994551,1544925715,1544372327,1533083128")

if __name__ == "__main__":

    emails = [
        "xueling.gao@helium10.com"
    ]
    for email in emails:
        add_account(email)