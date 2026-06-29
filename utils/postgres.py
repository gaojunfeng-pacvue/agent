from contextlib import closing

import psycopg2
import psycopg2.extras
import sqlalchemy
from psycopg2._psycopg import connection

import utils.templateutil as templateutil
import utils.config_utils as configutil

class PostgresClient:
    def __init__(
        self,
        connection_id='postgres',
        host=None,
        port=None,
        database=None,
    ):
        self.connection_id = connection_id

        self.user = self.get_pg_secret('USER')
        self.password = self.get_pg_secret('PASSWORD')
        self.host = host or self.config['host']
        self.port = port or self.config.get('port', 5432)
        self.database = database or self.config['database']


    def get_pg_secret(self, key: str):
        try:
            return configutil.get_secret(
                f'{self.connection_id.upper()}_{key}')
        except:
            return configutil.get_secret(f'POSTGRES_{key}')


    @property
    def config(self):
        return configutil.get(self.connection_id)

    def get_connect_url(self):
        return (
            f"postgresql://{self.user}:{self.password}@"
            f"{self.host}:{self.port}/"
            f"{self.database}"
        )

    def get_sqlalchemy_engine(
        self,
        pool_size=16,
        max_overflow=50,
        pool_timeout=5 * 60,
        echo=False,
        echo_pool=False,
        **kwargs,
    ):
        return sqlalchemy.create_engine(
            self.get_connect_url(),
            pool_size=pool_size,
            max_overflow=max_overflow,
            pool_timeout=pool_timeout,
            echo=echo,
            echo_pool=echo_pool,
            **kwargs,
        )

    def get_conn(self, **overrides) -> connection:
        options = {
            'host': self.host,
            'port': self.port,
            'dbname': self.database,
            'user': self.user,
            'password': self.password,
        }
        options.update(overrides)
        return psycopg2.connect(**options)

    def get_records(self, sql, params=None, template_params=None):
        return self.execute(sql, params, template_params=template_params, handler=lambda curs: curs.fetchall())

    def get_first(self, sql, params=None, template_params=None):
        return self.execute(sql, params, template_params=template_params, handler=lambda curs: curs.fetchone())

    def get_pandas_df(self, sql, params=None, template_params=None, **kwargs):
        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        from pandas.io import sql as psql
        with self.get_sqlalchemy_engine().begin() as conn:
            return psql.read_sql_query(sql, con=conn, params=params, **kwargs)

    def get_pandas_df_by_chunks(self, sql, params=None, template_params=None, chunksize=10000, **kwargs):
        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        from pandas.io import sql as psql
        with self.get_sqlalchemy_engine().begin() as conn:
            yield from psql.read_sql_query(sql, con=conn, params=params, chunksize=chunksize, **kwargs)

    def execute(self, sql, params=None, template_params=None, handler=None):
        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        with closing(self.get_conn()) as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
                cur.execute(sql, vars=params)
                if handler is not None:
                    return handler(cur)
