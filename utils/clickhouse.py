from clickhouse_driver import Client
import  utils.config_utils as configutil
import  utils.templateutil


class ClickhouseClient:
    def __init__(
        self,
        connection_id='clickhouse',
        host=None,
        port_http=None,
        port_native=None,
        database=None,
    ):
        self.connection_id = connection_id
        self.user = self.get_ch_secret('USER')
        self.password = self.get_ch_secret('PASSWORD')

        self.host = host or self.config['host']
        self.port_http = port_http or self.config.get('port_http', 8123)
        self.port_native = port_native or self.config.get('port_native', 9000)
        self.database = database or self.config['database']


    def get_ch_secret(self, key: str):
        print(self.connection_id.upper())
        try:

            return configutil.get_secret(
                f'{self.connection_id.upper()}_{key}')
        except:
            return configutil.get_secret(f'CLICKHOUSE_{key}')


    @property
    def config(self):
        return configutil.get(self.connection_id)

    def get_connect_url(self):
        return (
            f"clickhouse://{self.user}:{self.password}@"
            f"{self.host}:{self.port_http}/"
            f"{self.database}"
        )

    def get_conn(self, **overrides) -> Client:
        options = {
            'host': self.host,
            'port': self.port_native,
            'database': self.database,
            'user': self.user,
            'password': self.password,
        }
        options.update(overrides)
        client = Client(**options)
        return client

    def get_records(self, sql, params=None, template_params=None):
        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        with self.get_conn() as client:
            return client.execute(sql, params=params)

    def get_first(self, sql, params=None, template_params=None):
        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        with self.get_conn() as client:
            try:
                return next(client.execute_iter(sql, params=params))
            except StopIteration:
                return None


class ClickhouseClient:
    def __init__(
        self,
        connection_id='clickhouse',
        host=None,
        port_http=None,
        port_native=None,
        database=None,
    ):
        self.connection_id
    def get_pandas_df(self, sql, template_params=None):
        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        import pandas as pd
        rows, columns_defs = self.execute(sql, with_column_types=True)
        columns = [column_name for column_name, _ in columns_defs]
        return pd.DataFrame(rows, columns=columns)

    def execute(
        self,
        sql,
        params=None,
        template_params=None,
        with_column_types=False,
        types_check=False,
        settings=None,
    ):
        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        with self.get_conn() as conn:
            return conn.execute(
                sql,
                params=params,
                with_column_types=with_column_types,
                types_check=types_check,
                settings=settings,
            )

    def execute_with_progress(
        self,
        sql,
        params=None,
        template_params=None,
        with_column_types=False,
        types_check=False,
        settings=None,
    ):
        if not template_params:
            template_params = {}
        sql = templateutil.render(sql, **template_params)
        return self.get_conn().execute_with_progress(
            sql,
            params=params,
            with_column_types=with_column_types,
            types_check=types_check,
            settings=settings,
        )
