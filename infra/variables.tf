variable "region" {
  description = "AWS region; Canonical Ubuntu 24.04 AMI is resolved through public SSM metadata."
  type        = string
  default     = "us-east-1"
}

variable "repo_url" {
  description = "Public HTTPS clone URL of the submitted repository whose root contains scripts/start.sh. No embedded credentials."
  type        = string
  validation {
    condition     = can(regex("^https://(github.com|gitlab.com|bitbucket.org)/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", var.repo_url))
    error_message = "Supply a public GitHub, GitLab or Bitbucket HTTPS repository URL without credentials, query strings or shell characters."
  }
}

variable "repo_ref" {
  description = "Public branch or tag to clone (not a commit hash); pin a release tag for repeatable provisioning."
  type        = string
  default     = "main"
  validation {
    condition     = can(regex("^[A-Za-z0-9][A-Za-z0-9._/-]*$", var.repo_ref)) && !strcontains(var.repo_ref, "..")
    error_message = "Use a branch/tag with letters, digits, slash, underscore, dot and hyphen; traversal is not allowed."
  }
}

variable "allowed_cidr" {
  description = "Reviewer public IPv4 CIDR for browser/SSH access. Default denies useful remote access; set your actual /32."
  type        = string
  default     = "127.0.0.1/32"
  validation {
    condition     = can(cidrnetmask(var.allowed_cidr)) && var.allowed_cidr != "0.0.0.0/0"
    error_message = "Supply a valid restricted IPv4 CIDR; unrestricted 0.0.0.0/0 is not allowed for this demo."
  }
}

variable "key_name" {
  description = "Optional existing EC2 key-pair name for SSH. The private key must never enter Terraform configuration/state."
  type        = string
  default     = null
  nullable    = true
}

variable "instance_type" {
  description = "x86 T3 instance with 8 GiB or more for local CPU inference. No GPU required."
  type        = string
  default     = "t3.large"
  validation {
    condition     = contains(["t3.large", "t3.xlarge", "t3.2xlarge"], var.instance_type)
    error_message = "Choose t3.large, t3.xlarge or t3.2xlarge for this CPU-only topology."
  }
}

variable "disk_gib" {
  description = "Encrypted root disk for images, model cache, source data and runtime volumes; deleted on termination."
  type        = number
  default     = 50
  validation {
    condition     = var.disk_gib >= 40 && var.disk_gib <= 200 && floor(var.disk_gib) == var.disk_gib
    error_message = "Choose an integer root disk size between 40 and 200 GiB."
  }
}
