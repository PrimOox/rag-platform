output "docs_bucket" {
  value = aws_s3_bucket.docs.bucket
}
output "vectors_bucket" {
  value = aws_s3vectors_vector_bucket.vectors.vector_bucket_name
}
output "chunks_index" {
  value = aws_s3vectors_index.chunks.index_name
}