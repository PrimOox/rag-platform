# Step 6 — your turn. Create three resources here:
#
# 1. aws_s3_bucket             "docs"    -> bucket = "rag-docs"     (the raw documents)
# 2. aws_s3vectors_vector_bucket "vectors" -> vector_bucket_name = "rag-vectors"
# 3. aws_s3vectors_index       "chunks"  -> index_name = "chunks", in the vector bucket above,
#                                           data_type = "float32", dimension = 768,
#                                           distance_metric = "cosine"
#
# Why 768? It is the size of the vectors nomic-embed-text produces (make check printed it).
# Why cosine? It compares the direction of two vectors, which is what carries meaning here.
#
# Docs: https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3vectors_index
# Then expose the names in outputs.tf so the Python code can read them later.

resource "aws_s3_bucket" "docs" {
  bucket = "rag-docs"
}

resource "aws_s3vectors_vector_bucket" "vectors" {
  vector_bucket_name = "rag-vectors"
}

resource "aws_s3vectors_index" "chunks" {
  index_name         = "chunks"
  vector_bucket_name = aws_s3vectors_vector_bucket.vectors.vector_bucket_name
  data_type          = "float32"
  dimension          = 768
  distance_metric    = "cosine"
}
