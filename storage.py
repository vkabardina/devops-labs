import os
import boto3
from botocore.config import Config

# подключаемся к хранилищу
s3 = boto3.client(
    's3',
    endpoint_url=os.environ['S3_ENDPOINT'],
    aws_access_key_id=os.environ['S3_KEY'],
    aws_secret_access_key=os.environ['S3_SECRET'],
    region_name='us-east-1',
    config=Config(signature_version='s3v4'),
)
BUCKET = os.environ['S3_BUCKET']

# загрузить файл
def upload(path, key, content_type='application/octet-stream'):
    s3.upload_file(path, BUCKET, key, ExtraArgs={'ContentType': content_type})

# скачать файл
def download(key, path):
    s3.download_file(BUCKET, key, path)

# удалить файл
def delete(key):
    s3.delete_object(Bucket=BUCKET, Key=key)

# показать список файлов
def list_keys(prefix=''):
    resp = s3.list_objects_v2(Bucket=BUCKET, Prefix=prefix)
    return [o['Key'] for o in resp.get('Contents', [])]

# сделать временную ссылку
def presigned_url(key, seconds=60):
    return s3.generate_presigned_url(
        'get_object', Params={'Bucket': BUCKET, 'Key': key}, ExpiresIn=seconds)

if __name__ == '__main__':
    upload('photo.jpg', 'images/photo.jpg', 'image/jpeg')
    download('images/photo.jpg', 'copy.jpg')
    print('Файлы:', list_keys('images/'))

    # 10 файлов в docs/ и их общий размер
    for i in range(1, 11):
        s3.put_object(Bucket=BUCKET, Key=f'docs/file{i}.txt', Body=b'hello ' * i)
    resp = s3.list_objects_v2(Bucket=BUCKET, Prefix='docs/')
    print('Размер docs/:', sum(o['Size'] for o in resp['Contents']), 'байт')

    # проверка удаления
    delete('docs/file10.txt')
    print('После удаления:', len(list_keys('docs/')), 'файлов')

    print('Ссылка на 60 секунд:')
    print(presigned_url('images/photo.jpg'))