# Points the official AWS provider at Floci (local AWS on port 4566).
# For real AWS later: remove the endpoints block, the skip_* flags and the test keys.
terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.27" # 6.27+ has the S3 Vectors resources
    }
  }
}

provider "aws" {
  region     = "us-east-1"
  access_key = "test"
  secret_key = "test"

  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true # Floci serves buckets as localhost:4566/<bucket>

  endpoints {
    s3        = "http://localhost:4566"
    s3vectors = "http://localhost:4566"
    sts       = "http://localhost:4566"
    iam       = "http://localhost:4566"
  }
}
