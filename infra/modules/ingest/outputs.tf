output "bucket" { value = aws_s3_bucket.uploads.id }
output "queue_url" { value = aws_sqs_queue.uploads.id }
output "dlq_url" { value = aws_sqs_queue.dead_letter.id }
output "table" { value = aws_dynamodb_table.metadata.name }
output "function_name" { value = aws_lambda_function.worker.function_name }
