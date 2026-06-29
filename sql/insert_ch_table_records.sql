INSERT INTO {{ table_name }}
SELECT
    {{ columns_list }}
FROM s3(
    '{{ s3_path }}',
    '{{ s3_access_key }}',
    '{{ s3_secret_key }}',
    'Parquet',
    '{{ columns_description }}'
)
