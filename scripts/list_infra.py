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
        tenants, token = {}, None
        while True:  # count vectors per tenant, page by page
            kw = {"vectorBucketName": name, "indexName": ix["indexName"], "returnMetadata": True}
            if token:
                kw["nextToken"] = token
            page = sv.list_vectors(**kw)
            for v in page.get("vectors", []):
                t = (v.get("metadata") or {}).get("tenant", "?")
                tenants[t] = tenants.get(t, 0) + 1
            token = page.get("nextToken")
            if not token:
                break
        print(f"      vectors: {sum(tenants.values())}" + (f" {tenants}" if tenants else ""))
