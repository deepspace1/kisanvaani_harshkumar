terraform {
  required_version = ">= 1.6, < 2.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = {
      Project = "KisanVaani"
      Purpose = "Synthetic hackathon demonstration"
    }
  }
}

data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/noble/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

resource "aws_vpc" "demo" {
  cidr_block           = "10.46.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "kisanvaani-demo" }
}

resource "aws_internet_gateway" "demo" {
  vpc_id = aws_vpc.demo.id
}

resource "aws_subnet" "demo" {
  vpc_id                  = aws_vpc.demo.id
  cidr_block              = "10.46.1.0/24"
  map_public_ip_on_launch = true
}

resource "aws_route_table" "demo" {
  vpc_id = aws_vpc.demo.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.demo.id
  }
}

resource "aws_route_table_association" "demo" {
  subnet_id      = aws_subnet.demo.id
  route_table_id = aws_route_table.demo.id
}

resource "aws_security_group" "demo" {
  name_prefix = "kisanvaani-"
  description = "Restricted demonstration access; internal Docker services remain private"
  vpc_id      = aws_vpc.demo.id

  ingress {
    description = "Browser access from explicit reviewer CIDR"
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = [var.allowed_cidr]
  }
  ingress {
    description = "SSH from explicit reviewer CIDR, only usable when key_name is configured"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.allowed_cidr]
  }
  egress {
    description = "Package, model and image downloads"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "demo" {
  ami                         = data.aws_ssm_parameter.ubuntu.value
  instance_type               = var.instance_type
  subnet_id                   = aws_subnet.demo.id
  vpc_security_group_ids      = [aws_security_group.demo.id]
  associate_public_ip_address = true
  key_name                    = var.key_name
  user_data_replace_on_change = true
  depends_on                  = [aws_route_table_association.demo]

  metadata_options {
    http_tokens                 = "required"
    http_endpoint               = "enabled"
    http_put_response_hop_limit = 1
  }
  root_block_device {
    volume_type           = "gp3"
    volume_size           = var.disk_gib
    encrypted             = true
    delete_on_termination = true
  }
  credit_specification {
    cpu_credits = "standard"
  }

  user_data = <<-CLOUDINIT
    #!/bin/bash
    set -euo pipefail
    export DEBIAN_FRONTEND=noninteractive
    apt-get update
    apt-get install -y docker.io docker-compose-v2 git ripgrep ca-certificates
    systemctl enable --now docker
    git clone --depth 1 --branch '${var.repo_ref}' '${var.repo_url}' /opt/kisanvaani
    cat > /etc/systemd/system/kisanvaani.service <<'UNIT'
    [Unit]
    Description=KisanVaani synthetic cooperative demo
    Requires=docker.service
    After=docker.service network-online.target
    Wants=network-online.target
    [Service]
    Type=oneshot
    RemainAfterExit=yes
    WorkingDirectory=/opt/kisanvaani
    ExecStart=/bin/bash /opt/kisanvaani/scripts/start.sh
    ExecStop=/usr/bin/docker compose down
    TimeoutStartSec=3600
    [Install]
    WantedBy=multi-user.target
    UNIT
    systemctl daemon-reload
    systemctl enable --now kisanvaani.service
  CLOUDINIT

  tags = { Name = "kisanvaani-demo" }
}
