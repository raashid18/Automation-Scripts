# AI-Powered DevOps Platform – Automation Scripts

## Overview

This repository contains a collection of **DevOps and AIOps automation scripts** developed as part of an end-to-end DevSecOps and GitOps platform on AWS EKS.

The primary objective is to automate repetitive DevOps operations, simplify Kubernetes troubleshooting, improve infrastructure management, and introduce AI-assisted incident analysis using locally hosted Large Language Models (LLMs).

The scripts are developed primarily using **Python and Bash** and integrate with tools such as Kubernetes, AWS CLI, kubectl, Docker, and Ollama.

## Key Features

- **Kubernetes Automation:** Scripts for pod health checks, deployment monitoring, resource inspection, and troubleshooting.
- **AI-Powered Incident Analysis:** Python-based diagnostic tool using Ollama (`llama3.2:3b`) to analyze failing Kubernetes pods, collect logs and events, identify potential root causes, and suggest remediation commands.
- **DevOps Automation:** Scripts for automating repetitive operational tasks and deployment-related activities.
- **AWS Automation:** Utilities for interacting with AWS services through AWS CLI and Python.
- **Monitoring & Diagnostics:** Automated collection of Kubernetes events, pod descriptions, application logs, and workload status.
- **Security & Reliability:** Automation utilities supporting secure and reliable containerized environments.

## Technology Stack

| Category | Tools |
|---|---|
| Programming | Python, Bash |
| AI / AIOps | Ollama, Llama 3.2 (3B) |
| Containerization | Docker |
| Orchestration | Kubernetes, Amazon EKS |
| Cloud | AWS, AWS CLI |
| Automation | kubectl, Shell Scripts |
| CI/CD | Jenkins, GitHub |
| GitOps | Argo CD |

## Repository Structure

```text
ai-powered-devops-platform/
│
├── kubernetes/
│   ├── k8s_aiops.py
│   ├── pod_health_check.py
│   └── deployment_monitor.py
│
├── aws/
│   └── aws_automation.py
│
├── docker/
│   └── docker_cleanup.sh
│
├── scripts/
│   └── common_automation.sh
│
├── requirements.txt
└── README.md
```

*The structure above is illustrative. Update it as scripts are added.*

## Featured Automation Tool

### Kubernetes AI Diagnostic Tool (`k8s_aiops.py`)

A Python-based AIOps utility integrated with locally hosted Ollama and the `llama3.2:3b` model.

**Capabilities:**
- Detects failing Kubernetes pods.
- Collects pod logs, events, and detailed pod descriptions.
- Uses a local LLM to analyze diagnostic information.
- Identifies potential root causes.
- Generates recommended troubleshooting and remediation commands.
- Keeps diagnostic data local without sending cluster logs to external AI APIs.

## Getting Started

### Prerequisites

- Python 3
- Docker
- AWS CLI (for AWS-related scripts)
- kubectl
- Access to a Kubernetes cluster (for Kubernetes scripts)
- Ollama (for AI-powered diagnostics)

### Install Dependencies

```bash
git clone <repository-url>
cd ai-powered-devops-platform

pip install -r requirements.txt
```

### Configure Ollama

Install Ollama and download the required model:

```bash
ollama pull llama3.2:3b
```

Start Ollama:

```bash
ollama serve
```

### Run the AI Diagnostic Tool

Make sure your Kubernetes cluster is accessible:

```bash
kubectl get nodes
```

Then execute:

```bash
python kubernetes/k8s_aiops.py
```

## Security Considerations

- AI inference is performed locally using Ollama.
- Kubernetes diagnostic data is not intentionally sent to external AI APIs.
- AWS credentials should be configured using secure credential mechanisms.
- Avoid hardcoding passwords, access keys, tokens, or sensitive information.
- Review AI-generated remediation commands before executing them against production clusters.

## Project Goals

- Build reusable DevOps automation utilities.
- Reduce manual Kubernetes troubleshooting.
- Improve operational efficiency through Python and Bash automation.
- Explore practical AIOps implementation using local LLMs.
- Support reliable and secure cloud-native deployments.

## Author

**Your Name**

*Part of an End-to-End DevSecOps, GitOps & AIOps Platform built on AWS EKS.*
