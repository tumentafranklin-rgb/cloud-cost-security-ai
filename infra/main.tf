terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.region
}

variable "region" {
  description = "AWS region for the dashboard"
  type        = string
  default     = "us-east-1"
}

# Only a container running in AWS ECS can use this role
data "aws_iam_policy_document" "trust" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["ecs-tasks.amazonaws.com"]
    }
  }
}

# Every action here only reads. Nothing can be created, changed or deleted
data "aws_iam_policy_document" "read_only" {
  statement {
    sid = "ReadCosts"
    actions = [
      "ce:GetCostAndUsage",
      "ce:GetCostForecast",
    ]
    resources = ["*"]
  }

  statement {
    sid = "ReadResources"
    actions = [
      "cloudwatch:GetMetricData",
      "ec2:DescribeInstances",
      "ec2:DescribeSecurityGroups",
      "ec2:DescribeVolumes",
      "rds:DescribeDBInstances",
    ]
    resources = ["*"]
  }

  # Settings only. The dashboard can never open the files in a bucket
  statement {
    sid = "ReadStorageSettings"
    actions = [
      "s3:GetBucketPolicyStatus",
      "s3:GetBucketPublicAccessBlock",
      "s3:GetEncryptionConfiguration",
      "s3:ListAllMyBuckets",
    ]
    resources = ["*"]
  }

  statement {
    sid = "ReadKeyAge"
    actions = [
      "iam:ListAccessKeys",
      "iam:ListUsers",
    ]
    resources = ["*"]
  }
}

resource "aws_iam_role" "dashboard" {
  name               = "cost-dashboard-read-only"
  assume_role_policy = data.aws_iam_policy_document.trust.json
}

resource "aws_iam_role_policy" "dashboard" {
  name   = "read-only"
  role   = aws_iam_role.dashboard.id
  policy = data.aws_iam_policy_document.read_only.json
}

output "role_arn" {
  description = "Give this role to the dashboard container"
  value       = aws_iam_role.dashboard.arn
}