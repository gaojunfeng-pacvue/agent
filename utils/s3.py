import fnmatch
import logging
import os
from tempfile import NamedTemporaryFile
from urllib.parse import urlparse

import pandas as pd

import utils.awsutil as awsutil


def norm_s3_url(url):
    url = os.path.normpath(url)
    url = url.replace("s3:/", "s3://")
    return url


def parse_url(url):
    url = norm_s3_url(url)
    parsed = urlparse(url)

    if not parsed.scheme:
        return None, parsed.path

    if parsed.scheme != "s3":
        raise ValueError(f"Cannot parse {url} as an S3 url.")

    bucket = parsed.hostname
    key = parsed.path.strip("/")
    return bucket, key


def get_https_url(path=None):
    bucket, path = parse_url(path)
    return f"https://{bucket}.s3.amazonaws.com/{path}"


def upload_s3_object(
    s3_path: str,
    local_path: str,
) -> str:
    s3_client = awsutil.get_client('s3')
    bucket, key = parse_url(s3_path)
    s3_client.upload_file(local_path, bucket, key)
    return local_path


def download_s3_object(
    s3_path: str,
    local_path: str,
) -> str:
    s3_client = awsutil.get_client('s3')
    bucket, key = parse_url(s3_path)
    s3_client.download_file(bucket, key, local_path)
    return local_path


def copy_s3_object(
    src_path: str,
    dest_path: str,
) -> str:
    s3_resource = awsutil.get_resource('s3')
    src_bucket, src_key = parse_url(src_path)
    dest_bucket, dest_key = parse_url(dest_path)

    src_params = {
        'Bucket': src_bucket,
        'Key': src_key
    }
    bucket = s3_resource.Bucket(dest_bucket)
    bucket.copy(src_params, dest_key)
    return dest_path


def list_prefixes(
    bucket_name,
    prefix=None,
    delimiter=None,
    page_size=None,
    max_items=None,
):
    s3_client = awsutil.get_client('s3')
    prefix = prefix or ''
    delimiter = delimiter or ''
    config = {
        'PageSize': page_size,
        'MaxItems': max_items,
    }

    paginator = s3_client.get_paginator('list_objects_v2')
    response = paginator.paginate(Bucket=bucket_name, Prefix=prefix, Delimiter=delimiter, PaginationConfig=config)

    prefixes: list[str] = []
    for page in response:
        if 'CommonPrefixes' in page:
            prefixes.extend(common_prefix['Prefix'] for common_prefix in page['CommonPrefixes'])

    return prefixes


def _list_key_object_filter(keys, from_datetime=None, to_datetime=None):
    def _is_in_period(input_date) -> bool:
        if from_datetime is not None and input_date <= from_datetime:
            return False
        if to_datetime is not None and input_date > to_datetime:
            return False
        return True

    return [k['Key'] for k in keys if _is_in_period(k['LastModified'])]


def list_s3_objects(
    root_path: str,
    after_key=None,
):
    s3_client = awsutil.get_client('s3')
    paginator = s3_client.get_paginator('list_objects_v2')
    bucket, prefix = parse_url(root_path)

    options = {}
    if after_key:
        options['StartAfter'] = parse_url(after_key)[1]

    pages = paginator.paginate(
        Bucket=bucket,
        Prefix=f'{prefix}/',
        **options,
    )

    for page in pages:
        if 'Contents' not in page:
            continue

        for object in page['Contents']:
            key = object['Key']
            s3_path = f"s3://{bucket}/{key}"
            yield s3_path


def list_keys(
    bucket_name,
    prefix=None,
    delimiter=None,
    page_size=None,
    max_items=None,
    start_after_key: str | None = None,
    from_datetime=None,
    to_datetime=None,
    object_filter=None,
    apply_wildcard=False,
    trim_prefix=False,
):
    _original_prefix = prefix or ''
    _apply_wildcard = bool(apply_wildcard and '*' in _original_prefix)
    _prefix = _original_prefix.split('*', 1)[0] if _apply_wildcard else _original_prefix
    delimiter = delimiter or ''
    start_after_key = start_after_key or ''
    object_filter_usr = object_filter
    config = {
        'PageSize': page_size,
        'MaxItems': max_items,
    }

    paginator = awsutil.get_client('s3').get_paginator('list_objects_v2')
    response = paginator.paginate(
        Bucket=bucket_name,
        Prefix=_prefix,
        Delimiter=delimiter,
        PaginationConfig=config,
        StartAfter=start_after_key,
    )

    keys: list[str] = []
    for page in response:
        if 'Contents' in page:
            new_keys = page['Contents']
            if _apply_wildcard:
                new_keys = (k for k in new_keys if fnmatch.fnmatch(k['Key'], _original_prefix))
            if trim_prefix:
                for key in new_keys:
                    key['Key'] = key['Key'].replace(prefix, '')
            keys.extend(new_keys)
    if object_filter_usr is not None:
        return object_filter_usr(keys, from_datetime, to_datetime)

    return _list_key_object_filter(keys, from_datetime, to_datetime)


def get_sorted_s3_objects(root_path, after_key=None):
    return sorted(list_s3_objects(root_path, after_key=after_key))


def list_s3_subdirectories(
    root_path,
    after_key=None,
):
    s3_client = awsutil.get_client('s3')
    paginator = s3_client.get_paginator('list_objects_v2')
    bucket, prefix = parse_url(root_path)

    options = {}
    if after_key:
        options['StartAfter'] = parse_url(after_key)[1]

    pages = paginator.paginate(
        Bucket=bucket,
        Prefix=f"{prefix}/",
        Delimiter='/',
        **options,
    )

    for page in pages:
        if 'CommonPrefixes' not in page:
            continue

        for common_prefix in page['CommonPrefixes']:
            dir_name = common_prefix['Prefix']
            s3_path = f"s3://{bucket}/{dir_name}"
            yield s3_path


def get_key(key: str, bucket_name: str = None, use_secrets=False):
    s3_resource = awsutil.get_resource(service='s3', use_secrets=use_secrets)
    obj = s3_resource.Object(bucket_name, key)
    obj.load()
    return obj


def read_key(key: str, bucket_name: str = None) -> str:
    obj = get_key(key, bucket_name)
    return obj.get()['Body'].read().decode('utf-8')


def write_pandas_to_s3(df: pd.DataFrame, bucket, key, compression='gzip'):
    '''compression=None for no compression, otherwise will use gzip'''
    s3_client = awsutil.get_client('s3')

    with NamedTemporaryFile('wb') as file:
        df.to_csv(file, index=False, compression=compression)
        file.seek(0)
        s3_client.upload_file(file.name, bucket, key)


def gen_obj_key(epoch: str, bucket: str, subfolder: str, app: str, use_secrets=False) -> list:
    s3_client = awsutil.get_client('s3', use_secrets=use_secrets)
    paginator = s3_client.get_paginator('list_objects_v2')

    lst_key = []

    logging.info('\t\t\tSearching Keys for partition {}'.format(epoch))
    prefix = f'{subfolder}/{app}/' + epoch

    batches = paginator.paginate(Bucket=bucket, Prefix=prefix)

    for batch in batches:
        for i in batch['Contents']:
            lst_key.append(i['Key'])

    logging.info("\t\tFound {} Keys to pull for above list of partitions".format(len(lst_key)))
    return lst_key
