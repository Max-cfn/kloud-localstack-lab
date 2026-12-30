variable "allowed_account_id" {
  type        = string
  description = "Explicitly approved AWS sandbox account, never the production account."
  validation {
    condition     = can(regex("^[0-9]{12}$", var.allowed_account_id))
    error_message = "Supply the 12-digit sandbox account ID."
  }
}

provider "aws" {
  region              = var.region
  allowed_account_ids = [var.allowed_account_id]
  default_tags {
    tags = {
      Project = "kloud-localstack-lab"
      Purpose = "temporary-synthetic-test"
    }
  }
}
