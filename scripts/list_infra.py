"""Lists what exists on local AWS (Floci): S3 buckets, vector buckets and their indexes."""
import os

import boto3
from dotenv import load_dotenv

load_dotenv()
endpoint = os.getenv("AWS_ENDPOINT_URL", "http://localhost:4566")
s3 = boto3.client("s3", endpoint_url=endpoint)
sv = boto3.client("s3vectors", endpoint_url=endpoint)

print("S3 buckets:")
for b in s3.list_buckets().get("Buckets", []):
    print("  -", b["Name"])

print("Vector buckets:")
for vb in sv.list_vector_buckets().get("vectorBuckets", []):
    name = vb["vectorBucketName"]
    print("  -", name)
    for ix in sv.list_indexes(vectorBucketName=name).get("indexes", []):
        info = sv.get_index(vectorBucketName=name, indexName=ix["indexName"])["index"]
        print(f"      index {info['indexName']}: dimension={info['dimension']}, "
              f"metric={info['distanceMetric']}, type={info['dataType']}")
