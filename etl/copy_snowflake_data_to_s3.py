from utils import app_logging
from etl.utils import execute_snowflake_sql, delete_s3_dir
logger = app_logging.logger(__name__)


def replicate_to_s3(
        target: str,
        database_name: str,
        table_name: str,
        target_table_name: str,
        pattern: str = None,
        sql_query: dict = None,
        where_conditions: list[str] = None,
):
    error_occurred = False
    if pattern is not None:
        start, end = map(int, pattern.split('-'))
        for table_partition in range(start, end + 1):
            try:
                current_target_table_name = target_table_name.replace('$', str(table_partition))
                current_where_conditions = [
                    cond.replace('$', str(table_partition))
                    for cond in where_conditions
                ] if where_conditions else None
                delete_s3_dir(database_name, current_target_table_name)
                execute_snowflake_sql(
                    database_type=target,
                    database_name=database_name,
                    table_name=table_name,
                    target_table_name=current_target_table_name,
                    sql_query=sql_query,
                    where_conditions=current_where_conditions,
                )
                logger.info(f"Successfully processed {current_target_table_name} "
                            f"with conditions {current_where_conditions}.")
            except Exception as e:
                if "No files Found on" in str(e):
                    logger.warning(f"No files found on {current_target_table_name}. Skipping.")
                elif "001003 (42000)" in str(e):
                    logger.warning(f"Table {current_target_table_name} does not exist. Skipping.")
                else:
                    logger.error(f"Error processing {current_target_table_name}"
                                 f": {e}")
                    error_occurred = True
                continue
    else:
        delete_s3_dir(database_name, target_table_name)
        execute_snowflake_sql(
            database_type=target,
            database_name=database_name,
            table_name=table_name,
            target_table_name=target_table_name,
            sql_query=sql_query,
            where_conditions=where_conditions,
        )
        logger.info(f"Successfully processed {target_table_name} "
                    f"with conditions {where_conditions}.")
    if error_occurred:
        raise Exception("One or more errors occurred during the processing.")
