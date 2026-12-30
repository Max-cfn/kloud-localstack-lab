terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "5.100.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "2.7.1"
    }
  }
}

variable "lab_id" { type = string }
variable "region" {
  type    = string
  default = "eu-west-3"
}

data "archive_file" "worker" {
  type        = "zip"
  source_file = "${path.module}/../../app/handler.py"
  output_path = "${path.module}/.terraform/worker.zip"
}

module "ingest" {
  source      = "../modules/ingest"
  lab_id      = var.lab_id
  lambda_zip  = data.archive_file.worker.output_path
  lambda_hash = data.archive_file.worker.output_base64sha256
}

output "bucket" { value = module.ingest.bucket }
output "queue_url" { value = module.ingest.queue_url }
output "dlq_url" { value = module.ingest.dlq_url }
output "table" { value = module.ingest.table }
output "function_name" { value = module.ingest.function_name }
output "region" { value = var.region }
