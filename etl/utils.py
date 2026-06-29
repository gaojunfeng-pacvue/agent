import pandas as pd
from sqlalchemy import text
import utils.config_utils as configutil
import utils.app_logging as app_logging

import utils.awsutil as awsutil
import utils.templateutil as templateutil
import utils.clickhouse as clickhouse
import utils.postgres as postgres
import utils. snowflake as snowflake
import utils.s3 as s3
import awswrangler as wr
logger = app_logging.logger(__name__)
def delete_s3_dir(
        database_name: str,
        table_name: str,
) -> None:

    s3_client = awsutil.get_client('s3')
    bucket_name = configutil.get('s3')['bucket_name']
    data_folder = configutil.get('s3')['data_folder']
    s3_path = f"{data_folder}/{database_name}/{table_name}/"
    try:
        keys = s3.list_keys(bucket_name, prefix=s3_path)
        if keys:
            logger.info(f"Found {len(keys)} objects to delete in {s3_path}")
            for i in range(0, len(keys), 1000):
                batch = keys[i:i + 1000]
                s3_client.delete_objects(
                    Bucket=bucket_name,
                    Delete={'Objects': [{'Key': key} for key in batch]}
                )
            logger.info(f"Successfully deleted all objects in {s3_path}")
        else:
            logger.info(f"No objects found in {s3_path}")

    except Exception as e:
        logger.error(f"Failed to delete objects in {s3_path}: {e}")


def execute_snowflake_sql(
        database_type: str,
        database_name: str,
        table_name: str,
        target_table_name: str,
        sql_query: dict,
        where_conditions: list[str],
) -> None:
    sql_query = sql_query or {}
    where_conditions = where_conditions or []
    if database_type == "pg":
        if database_name.startswith('postgres_'):
            pg_client = postgres.PostgresClient(connection_id=database_name)
        else:
            pg_client = postgres.PostgresClient(connection_id=f"postgres_{database_name}")
        columns_info = pg_client.get_records(
            f"SELECT column_name FROM information_schema.columns WHERE table_name = '{target_table_name}';"
        )
        # columns rename
        columns_str = ', '.join([f'{sql_query.get(col[0], col[0])} AS "{col[0]}"' for col in columns_info])
    if database_type == "ch":
        if database_name.startswith('clickhouse_'):
            ch_client = clickhouse.ClickhouseClient(connection_id=database_name)
        else:
            ch_client = clickhouse.ClickhouseClient(connection_id=f'clickhouse_{database_name}')
        columns_info = ch_client.get_records(
            f"SELECT name FROM system.columns WHERE table = '{target_table_name}';"
        )
        # columns rename
        columns_str = ', '.join([
            f'dateadd(\'day\', {col[0]}, \'1970-01-01\')::date AS "{col[0]}"' if col[0] == 'eventDate' else
            f'{sql_query.get(col[0], col[0])} AS "{col[0]}"'
            for col in columns_info
        ])

    sf_client = snowflake.SnowflakeClient(connection_id=f"snowflake_{database_name}")
    where_clause = ''
    if where_conditions:
        where_clause = ' WHERE ' + ' AND '.join(where_conditions)
    sqlquery = f"SELECT {columns_str} FROM {table_name} {where_clause}"
    logger.info(f"Executing sqlquery is {sqlquery}")

    execute_sql = templateutil.render(
        content='file:///home/junfeng/Documents/work/agent/sql/copy_snowflake_data_to_s3.sql',
        **{
            'stage': configutil.get("snowflake_copy_location")["stage"],
            'data_folder': configutil.get("s3")["data_folder"],
            'database_name': database_name,
            'table_name': target_table_name,
            'sqlquery': sqlquery,
            'file_format': configutil.get("snowflake_copy_location")["file_format"],
            'single': configutil.get("snowflake_copy_location")["single"],
            'header': configutil.get("snowflake_copy_location")["header"],
            'max_file_size': configutil.get("snowflake_copy_location")["max_file_size"],
        },
    )
    logger.info(f"snowflake copy sql text is {execute_sql}")
    sf_client.execute(execute_sql)


def describe_ch_table_columns_for_parquet(
        database_name: str,
        table_name: str
) -> dict[str, str]:
    """
        returns dict {column:type} with parquet compatible types
    """
    if database_name.startswith('clickhouse_'):
        ch_client = clickhouse.ClickhouseClient(connection_id=database_name)
    else:
        ch_client = clickhouse.ClickhouseClient(connection_id=f'clickhouse_{database_name}')
    columns_info = ch_client.get_pandas_df(
        f"describe table {table_name};"
    )[['name', 'type']]

    columns_info['type'] = columns_info['type'].replace(
        [r'(?i)enum.+', r'(?i)json.+?', '(?i)time32', '(?i)fixed_size_binary', '(?i)UUID', r'(?i)uint\d+',
         r'(?i)int\d+'],
        ['String', 'String', 'String', 'String', 'String', 'int', 'int'],
        regex=True,
    )

    columns_info = columns_info.set_index('name').to_dict()['type']

    return columns_info


def write_s3file_to_ch_sql(
        s3_path: str,
        s3_access_key: str,
        s3_secret_key: str,
        database_name: str,
        table_name: str,
        table_columns_info: dict[str, str]
) -> None:
    if database_name.startswith('clickhouse_'):
        ch_client = clickhouse.ClickhouseClient(connection_id=database_name)
    else:
        ch_client = clickhouse.ClickhouseClient(connection_id=f'clickhouse_{database_name}')
    sqlquery = templateutil.render(
        content='/home/junfeng/Documents/work/agent/sql/insert_ch_table_records.sql',
        **{
            's3_path': s3_path,
            's3_access_key': s3_access_key,
            's3_secret_key': s3_secret_key,
            'columns_description': ', '.join([f'{c} {c_type}' for c, c_type in table_columns_info.items()]),
            'columns_list': ', '.join([f'{c}' for c in table_columns_info.keys()]),
            'table_name': table_name,
        },
    )
    ch_client.get_first(sqlquery)


def replicate_to_db(
        target: str,
        database_name: str,
        target_table_name: str,
        delete_conditions: str,
):
    boto3_session = awsutil.get_session()
    s3_client = awsutil.get_client('s3')
    bucket_name = configutil.get('s3')['bucket_name']
    data_folder = configutil.get('s3')['data_folder']
    chunk_size = configutil.get('s3')['chunk_size']
    s3_path = f"{data_folder}/{database_name}/{target_table_name}/"
    response = s3_client.list_objects_v2(Bucket=bucket_name, Prefix=s3_path)
    is_loop = False
    if target == 'pg':
        pg_client = postgres.PostgresClient(connection_id=f"postgres_{database_name}")
        engine = pg_client.get_sqlalchemy_engine()
        with engine.connect() as conn:
            delete_stmt = f'DELETE FROM "{target_table_name}" {delete_conditions};'
            logger.info(f" delete_stmt : {delete_stmt}")
            conn.execute(delete_stmt)
            df_sum_cnt = 0
            if is_loop:
                if "Contents" in response:
                    file_paths = [f"s3://{bucket_name}/{obj['Key']}" for obj in response["Contents"]]
                    for full_s3_path in file_paths:
                        df = wr.s3.read_parquet(
                            path=full_s3_path,
                            boto3_session=boto3_session,
                            use_threads=False,
                        )
                        logger.info(f"Read {full_s3_path} cnt {len(df)}")
                        df_sum_cnt += len(df)
                        df.to_sql(target_table_name, engine, if_exists='append', index=False, chunksize=chunk_size)
            else:
                full_s3_path = f"s3://{bucket_name}/{s3_path}*"
                df = wr.s3.read_parquet(
                    path=full_s3_path,
                    boto3_session=boto3_session,
                    use_threads=False,
                )
                logger.info(f"Read {full_s3_path} cnt {len(df)}")
                df_sum_cnt += len(df)
                df.to_sql(target_table_name, engine, if_exists='append', index=False, chunksize=chunk_size)
            logger.info(f"Write postgres cnt {df_sum_cnt}")
    elif target == 'ch':
        parquet_dtype = describe_ch_table_columns_for_parquet(
            database_name=database_name,
            table_name=target_table_name,
        )
        logger.info(f"Parquet dtype : {parquet_dtype}")
        if is_loop:
            if "Contents" in response:
                file_paths = [f"https://{bucket_name}.s3.amazonaws.com/{obj['Key']}" for obj in response["Contents"]]
                for full_s3_path in file_paths:
                    write_s3file_to_ch_sql(
                        database_name=database_name,
                        table_name=target_table_name,
                        s3_path=full_s3_path,
                        s3_access_key=configutil.get_secret('AWS_ACCESS_KEY_ID'),
                        s3_secret_key=configutil.get_secret('AWS_SECRET_ACCESS_KEY'),
                        table_columns_info=parquet_dtype,
                    )
                    logger.info(f"{full_s3_path} Write Success")
                    time.sleep(5)
        else:
            full_s3_path = f"https://{bucket_name}.s3.amazonaws.com/{s3_path}*"
            write_s3file_to_ch_sql(
                database_name=database_name,
                table_name=target_table_name,
                s3_path=full_s3_path,
                s3_access_key=configutil.get_secret('AWS_ACCESS_KEY_ID'),
                s3_secret_key=configutil.get_secret('AWS_SECRET_ACCESS_KEY'),
                table_columns_info=parquet_dtype,
            )
            logger.info(f"{full_s3_path} Write Success")
        logger.info("Finished processing S3 files")
    else:
        raise ValueError(f"Invalid target: {target}")
