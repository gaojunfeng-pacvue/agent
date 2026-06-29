import os

import yaml

import utils.awsutil as awsutil
import  utils.cacheutil  as cacheutil
import  utils.iterutil  as iterutil

ENV = os.environ.get('ENVIRONMENT') or 'dev'


@iterutil.list_func
def get_valid_yaml_configs(*paths):
    for path in paths:
        if os.path.exists(path):
            with open(path, 'rt') as f:
                src = f.read()
                yield yaml.safe_load(src)


def get(*keys):
    config = get_valid_yaml_configs(
        './config/local.yaml',
        f'./config/dev.yaml',
        './config/base.yaml',
    )
    return _get_config(config, *keys)


def get_secret(key):
    if ENV == 'dev':
        return os.environ[key]
    secret = _load_aws_secret()
    return secret[key]


def _get_config(configs, *keys):
    for config in configs:
        value = iterutil.reach(config, *keys)
        if value is not None:
            return value


@cacheutil.cache_one
def _load_aws_secret():
    secret_name = get('aws', 'secret_name')
    client = awsutil.get_client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    src = response['SecretString']
    return yaml.safe_load(src)
