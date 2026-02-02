from typing import Any

import boto3
from botocore.exceptions import ClientError

from storage.config import StorageSetting


class S3Storage:
    def __init__(self, settings: StorageSetting) -> None:
        self.bucket = settings.bucket_name

        self.client = boto3.client(
            "s3",
            endpoint_url=settings.endpoint_url,
            aws_access_key_id=settings.access_key,
            aws_secret_access_key=settings.secret_key,
            region_name=settings.region,
        )
        self._ensure_bucket_exists()

    def _ensure_bucket_exists(self):
        try:
            self.client.head_bucket(Bucket=self.bucket)
        except ClientError:
            try:
                self.client.create_bucket(Bucket=self.bucket)
                print(f"Bucket '{self.bucket}' created.")
            except ClientError as e:
                print(f"critical Error creating bucket: {e}")
                raise

    def upload(self, key: str, content_type: str, data: Any):
        try:
            self.client.put_object(
                Bucket=self.bucket, Key=key, Body=data, ContentType=content_type
            )
        except ClientError as e:
            print(f"upload error: {e}")
            raise

    def download(self, key: str) -> Any:
        try:
            response = self.client.get_object(Bucket=self.bucket, Key=key)
            raw_data = response["Body"].read()

            return raw_data
        except ClientError as e:
            print(f"upload error: {e}")
            raise
