DevOps & Cloud Automation Scripts

A curated collection of reusable automation scripts built to streamline server provisioning, container management, CI/CD workflows, and cloud operations.

Overview

This repository serves as a central toolkit for automating repetitive infrastructure and operational tasks across Linux servers, Docker environments, Kubernetes clusters, and AWS resources.

What's Inside

• Server & OS Setup: Shell scripts for configuring Ubuntu servers, installing DevOps tools (Docker, Jenkins, SonarQube, Trivy), and hardening system settings.
• AWS & Cloud Automation: Python (boto3) and AWS CLI scripts for managing EC2 instances, S3 backups, ECR repositories, and VPC cleanup.
• CI/CD & Container Utilities: Helper scripts for automating builds, security scans, health checks, and log management.
• Kubernetes & GitOps Helpers: Utilities for cluster diagnostics, port-forwarding, and manifest automation.

Prerequisites

Depending on the script you run, ensure you have the relevant tools installed:
• Bash / Zsh (Linux or macOS)
• Python 3.10+ (boto3, pyyaml)
• AWS CLI configured (aws configure)
• Docker & kubectl

Usage

1. Clone the repository:bash
git clone https://github.com<your-repo-name>.git
cd <your-repo-name>
Use code with caution.
2. Make a shell script executable and run it:bash
chmod +x path/to/script.sh
./path/to/script.sh
Use code with caution.
3. Run a Python automation script:bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python path/to/script.py

Security Best Practices

• Never hardcode AWS keys, GitHub tokens, or passwords inside scripts—use environment variables, AWS IAM roles, or .env files excluded via .gitignore.
• Always test destructive cloud scripts in a non-production environment first.
Would you like to tell me the exact repository name and the specific scripts you're starting with (e.g., Bash, Python boto3, Ansible, or Terraform) so I can tailor the folder structure and usage examples?
