import boto3
from utils import config_utils as configutil

def get_client(service, region_name='us-east-1', use_secrets=False):
    session = get_session(region_name=region_name, use_secrets=use_secrets)
    return session.client(service)


def get_resource(service, region_name='us-east-1', use_secrets=False):
    session = get_session(region_name, use_secrets=use_secrets)
    return session.resource(service)


def get_session(region_name='us-east-1', use_secrets=False):
    if use_secrets:
        return boto3.Session(
            region_name=region_name,
            aws_access_key_id=configutil.get_secret('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=configutil.get_secret('AWS_SECRET_ACCESS_KEY')
        )

    return boto3.Session(region_name=region_name)
