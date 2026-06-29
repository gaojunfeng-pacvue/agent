from utils import app_logging
import utils.snowflake as snowflake
import utils.config_utils as configutil
import utils.templateutil as templateutil
logger = app_logging.logger(__name__)


def delete_from_add_snowflake(database_name: str, table_name: str, delete_conditions: str,add_conditions: str) -> None:
    """Delete data from a Snowflake table based on specified conditions."""
    sf_client = snowflake.SnowflakeClient(connection_id=f"snowflake_{database_name}")

    delete_sql = templateutil.render(
        content='file:///home/junfeng/Documents/work/agent/sql/delet_configuration_from_sf.sql',
        **{
            'table_name': table_name,
            'delete_conditions': delete_conditions
        },
    )
    logger.info(f"Executing delete SQL: {delete_sql}")
    sf_client.execute(delete_sql)
    logger.info(f"Data deleted from {table_name} where {delete_conditions}")
    add_sql=templateutil.render(
        content='file:///home/junfeng/Documents/work/agent/sql/insert_configuration_table.sql',
        **{
            'table_name': table_name,
            'add_conditions': add_conditions
        },
    )
    sf_client.execute(add_sql)
    logger.info(f"Executing delete SQL: {add_sql}")
    