variable "lab_id" {
  type        = string
  description = "Unique lowercase identifier for disposable resources."
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{5,23}[a-z0-9]$", var.lab_id))
    error_message = "Use 7-25 lowercase letters, digits or hyphens; start and end with an alphanumeric character."
  }
}

variable "lambda_zip" {
  type = string
}

variable "lambda_hash" {
  type = string
}
