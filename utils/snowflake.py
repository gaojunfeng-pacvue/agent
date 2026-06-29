

from utils import config_utils as configutil
import contextlib
from io import StringIO
from typing import Iterable
import snowflake.connector
import snowflake.connector.pandas_tools
import sqlalchemy
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
from snowflake.connector import util_text
from snowflake.sqlalchemy import URL
from utils import config_utils as configutil
from utils import templateutil as templateutil
import logging
logger = logging.getLogger(__name__)
class SnowflakeClient:
    def __init__(
        self,
        connection_id='snowflake',
        schema=None,
        database=None,
        warehouse=None,
        role=None,
    ):
        self.connection_id = connection_id
        self.account = configutil.get_secret('SNOWFLAKE_ACCOUNT')
        self.user = self.get_sf_secret('USER')
        self.schema = schema or self.config['schema']
        self.database = database or self.config['database']
        self.role = role or self.config['role']
        self.warehouse = warehouse or self.config['warehouse']
    @property
    def config(self):
        return configutil.get(self.connection_id)

    def get_sf_secret(self, key: str):
        try:
            return configutil.get_secret(
                f'{self.connection_id.upper()}_{key}')
        except:
            return configutil.get_secret(f'SNOWFLAKE_{key}')

    @property
    def private_key(self):
        private_key = self.get_sf_secret('PRIVATE_KEY').encode()
        try:
            private_key_password = self.get_sf_secret('PRIVATE_KEY_PASSWORD').encode()
        except (AttributeError, KeyError):
            private_key_password = None

        p_key = serialization.load_pem_private_key(
            private_key,
            password=private_key_password,
            backend=default_backend()
        )
        return p_key.private_bytes(
            encoding=serialization.Encoding.DER,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )

    def get_connect_url(self):
        return URL(
            account=self.account,
            user=self.user,
            schema=self.schema,
            database=self.database,
            warehouse=self.warehouse,
            role=self.role,
            paramstyle='pyformat',
        )

    def get_connection(self, autocommit: bool = True, **overrides):
        kwargs = dict(
            private_key=self.private_key,
            account=self.account,
            user=self.user,
            schema=self.schema,
            database=self.database,
            warehouse=self.warehouse,
            role=self.role,
            autocommit=autocommit,
            paramstyle='pyformat',
        )
        kwargs.update(overrides)
        return snowflake.connector.connect(**kwargs)

    @contextlib.contextmanager
    def snowflake_cursor(self, **overrides):
        conn = self.get_connection(**overrides)
        cs = conn.cursor(snowflake.connector.DictCursor)
        try:
            yield cs
        finally:
            cs.close()
            conn.close()

    def get_sqlalchemy_engine(self):
        url = self.get_connect_url()
        return sqlalchemy.create_engine(
            url,
            connect_args={
                'private_key': self.private_key,
            }
        )

    def fetch_all(
        self,
        sql,
        params=None,
        template_params=None,
        **kwargs
    ):
        return self.execute(
            sql,
            params=params,
            template_params=template_params,
            handler=lambda cursor: cursor.fetchall(),
            **kwargs,
        )

    def get_records(self, sql, params=None, template_params=None, **kwargs):
        return self.fetch_all(sql, params=params, template_params=template_params, **kwargs)

    def fetch_one(
        self,
        sql,
        params=None,
        template_params=None,
        **kwargs
    ):
        return self.execute(
            sql,
            params=params,
            template_params=template_params,
            handler=lambda cursor: cursor.fetchone(),
            **kwargs,
        )

    def fetch_one_value(
        self,
        sql,
        params=None,
        template_params=None,
        **kwargs
    ):
        return list(
            self.fetch_one(
                sql,
                params=params,
                template_params=template_params,
                **kwargs,
            ).values()
        )[0]

    def fetch_all_values(
        self,
        sql,
        params=None,
        template_params=None,
        **kwargs
    ):
        return [list(row.values())[0] for row in self.fetch_all(
            sql,
            params=params,
            template_params=template_params,
            **kwargs,
        )]

    def execute(self, sql, params=None, template_params=None, handler=None, **kwargs):
        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        with self.snowflake_cursor() as cursor:
            response = cursor.execute(sql, params, **kwargs)
            if handler is not None:
                return handler(cursor)
            return response

    def execute_multi_statement(self, sql, template_params=None):
        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        split_statements = util_text.split_statements(StringIO(sql))
        sql_list: Iterable[str] = [
            sql_string for sql_string, _ in split_statements if sql_string
        ]
        if not sql_list:
            raise ValueError('List of SQL statements is empty')

        results = []

        with self.snowflake_cursor() as cursor:
            for sql in sql_list:
                logger.info(sql)
                response = cursor.execute(sql)
                results.append(response.fetchall())
        return results

    def get_pandas_df(self, sql, params=None, template_params=None, **kwargs):
        from pandas.io import sql as psql

        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        logger.info(sql)
        engine = self.get_sqlalchemy_engine()

        with engine.connect() as connection:
            return psql.read_sql(sql, con=connection, params=params, **kwargs)

    def upload_pandas_df(
        self,
        df,
        table_name,
        connection: snowflake.connector.SnowflakeConnection = None,
        auto_create_table=True,
        quote_identifiers=False,
        **kwargs,
    ):
        database, schema, table_name = table_name.strip(' \t\r\n').split('.')
        if not connection:
            connection = self.get_connection()

        upload_result = snowflake.connector.pandas_tools.write_pandas(
            conn=connection,
            df=df,
            auto_create_table=auto_create_table,
            quote_identifiers=quote_identifiers,
            database=database,
            schema=schema,
            table_name=table_name,
            **kwargs,
        )

        if not upload_result[0]:
            raise RuntimeError('Data upload failed!')

        return upload_result
