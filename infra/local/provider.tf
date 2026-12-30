locals {
  endpoint = "http://127.0.0.1:4566"
}

provider "aws" {
  region                      = var.region
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true
  endpoints {
    s3             = local.endpoint
    sqs            = local.endpoint
    lambda         = local.endpoint
    dynamodb       = local.endpoint
    iam            = local.endpoint
    sts            = local.endpoint
    cloudwatchlogs = local.endpoint
  }
}
