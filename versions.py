from storage import s3, BUCKET

KEY = 'notes.txt'

# 1. Включаем версии и загружаем файл дважды
s3.put_bucket_versioning(Bucket=BUCKET, VersioningConfiguration={'Status': 'Enabled'})
s3.put_object(Bucket=BUCKET, Key=KEY, Body='Версия 1'.encode())
s3.put_object(Bucket=BUCKET, Key=KEY, Body='Версия 2'.encode())
for v in s3.list_object_versions(Bucket=BUCKET, Prefix=KEY).get('Versions', []):
    print(v['VersionId'], v['LastModified'], 'последняя:', v['IsLatest'])

# 2. Удаляем файл: данные остаются, появляется маркер удаления
s3.delete_object(Bucket=BUCKET, Key=KEY)
markers = s3.list_object_versions(Bucket=BUCKET, Prefix=KEY).get('DeleteMarkers', [])
print('Маркеров удаления:', len(markers))

# 3. Убираем маркер, и файл возвращается
for m in markers:
    s3.delete_object(Bucket=BUCKET, Key=KEY, VersionId=m['VersionId'])
text = s3.get_object(Bucket=BUCKET, Key=KEY)['Body'].read().decode()
print('Восстановлено:', text)

# 4. Файлы из tmp/ удаляются через 1 день
s3.put_bucket_lifecycle_configuration(
    Bucket=BUCKET,
    LifecycleConfiguration={'Rules': [{
        'ID': 'tmp-cleanup', 'Status': 'Enabled',
        'Filter': {'Prefix': 'tmp/'}, 'Expiration': {'Days': 1}}]})
print('Правила:', s3.get_bucket_lifecycle_configuration(Bucket=BUCKET)['Rules'])