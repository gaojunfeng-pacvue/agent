from mcp.server.fastmcp import FastMCP
import utils.config_utils as configutil
import utils.snowflake as snowflake
import utils.app_logging as app_logging
import etl.copy_snowflake_data_to_s3 as copy_snowflake_data_to_s3
import etl.read_s3file_to_db as  read_s3file_to_db
import etl.delete_data_from_snowflake as delete_data_from_snowflake
from utils.db_setting import DB_CONFIGS
import json
mcp = FastMCP("prod_to_stg")
logger = app_logging.logger(__name__)
@mcp.tool()
def add_account(email) -> str:
    """将生产环境的账号 a 同步到测试环境的账号"""
    res=search_account_id(email)
    # res=email
# 1547622176 、1547372506、1547498694、1547498704
# 1547559951、1547560142、1547560143、1547560145

    if res is None:
        logger.info(f"未找到邮箱 {email} 对应的账号")
        return f"未找到邮箱 {email} 对应的账号"
    else:
        
        logger.info(f"找到邮箱 {email} 对应的账号 ID 为 {res}")
        modify_snowflake_configuration(res)
        db_info=DB_CONFIGS['h10_main']
        for table_name in db_info.keys():
            if db_info[table_name]['batch']==1:
                try:
                    replicate_sf_data_to_qa_env('h10_main',table_name)
                except Exception as e:
                    logger.warning(f"同步表 {table_name} 失败，错误信息：{e}")
        for table_name in db_info.keys():
            if db_info[table_name]['batch']==2:
                try:
                    replicate_sf_data_to_qa_env('h10_main',table_name)
                except Exception as e:
                    logger.warning(f"同步表 {table_name} 失败，错误信息：{e}")
        return f"已成功将生产环境的账号 {email} 同步到测试环境"
    # 确保 email 是列表格式

    # for email_addr in email_list:
    #     try:
    #         res = search_account_id(email_addr)
    #         if res is None:
    #             results.append(f"❌ {email_addr}: 未找到邮箱对应的账号")
    #         else:
    #             logger.info(f"找到邮箱 {email_addr} 对应的账号 ID 为 {res}")
    #             # 这里可以添加实际的同步逻辑
    #             # modify_snowflake_configuration(res)
    #             # db_info=DB_CONFIGS['h10_main']
    #             # for table_name in db_info.keys():
    #             #     if db_info[table_name]['batch']==1:
    #             #         try:
    #             #             replicate_sf_data_to_qa_env('h10_main',table_name)
    #             #         except Exception as e:
    #             #             logger.warning(f"同步表 {table_name} 失败，错误信息：{e}")
    #             # for table_name in db_info.keys():
    #             #     if db_info[table_name]['batch']==2:
    #             #         try:
    #             #             replicate_sf_data_to_qa_env('h10_main',table_name)
    #             #         except Exception as e:
    #             #             logger.warning(f"同步表 {table_name} 失败，错误信息：{e}")
    #             results.append(f"✅ {email_addr}: 已成功同步到测试环境")
    #     except Exception as e:
    #         logger.error(f"同步账号 {email_addr} 失败：{e}")
    #         results.append(f"❌ {email_addr}: 同步失败 - {str(e)}")
    
 


def modify_snowflake_configuration(condition:str):
    """修改 Snowflake 配置表，condition 是修改条件"""

    delete_data_from_snowflake.delete_from_add_snowflake('sandbox_db','pacvue_qa_env_data_sync_config', "DATABASE_NAME='h10_main'",condition)

    logger.info(f"修改 Snowflake 配置表，condition 是修改条件 {condition}")

def search_account_id(email:str) -> str:
    """根据邮箱搜索账号 ID"""
    sf_client = snowflake.SnowflakeClient(connection_id=f"snowflake_h10_main")
    
    sql_query = f"select _UID AS id from h10_analytics.h10_main.user where email = '{email}'"
    logger.info(f"执行 SQL 查询: {sql_query}")
    result = sf_client.get_records(sql_query)
 
    if result is None or len(result) == 0:
        return  None
    return result[0]['ID']

def replicate_sf_data_to_qa_env(        database_name: str,
        target_table_name: str,) -> str:
    """将生产环境的 Snowflake 数据同步到测试环境"""

    config_table_name = configutil.get("snowflake_copy_location")["config_table_name"]
    sf_client = snowflake.SnowflakeClient(connection_id=f"snowflake_{database_name}")
    columns_info = sf_client.get_pandas_df(
        f"SELECT * FROM {config_table_name} "
        f"WHERE database_name = '{database_name}' and target_table_name ='{target_table_name}';"
    )
    if columns_info.empty:
        raise Exception(f"No configuration found for {database_name}.{target_table_name}.")
    logger.info(f"Copy snowflake data to s3 for {database_name}.{target_table_name} start.")
    copy_snowflake_data_to_s3.replicate_to_s3(
        target=columns_info["database_type"].iloc[0],
        database_name=database_name,
        table_name=columns_info["source_table_name"].iloc[0],
        target_table_name=target_table_name,
        pattern=columns_info["pattern"].iloc[0],
        sql_query=json.loads(columns_info["sql_query"].iloc[0]),
        where_conditions=json.loads(columns_info["where_conditions"].iloc[0]),
    )
    logger.info(f"Copy snowflake data to s3 for {database_name}.{target_table_name} end.")
    logger.info(f"Read s3 file to db for {database_name}.{target_table_name} start.")
    read_s3file_to_db.exec_replicate_to_db(
        target=columns_info["database_type"].iloc[0],
        database_name=database_name,
        target_table_name=target_table_name,
        delete_conditions=columns_info["delete_conditions"].iloc[0],
        pattern=columns_info["pattern"].iloc[0],
    )
    logger.info(f"Read s3 file to db for {database_name}.{target_table_name} end.")
    return "将生产环境的 Snowflake 数据同步到测试环境"


def delete_account(a:str) -> str:
    """将测试环境的账号 a 删除"""

    return f"将测试环境的账号 {a} 删除"
def run_mcp():
    """运行 MCP 服务"""
    mcp.run('sse')

# if __name__ == "__main__":
#     # 默认 stdio 传输；也可 mcp.run(transport="stdio")
#     mcp.run('sse')