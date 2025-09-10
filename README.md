# DevSecOps CI/CD Pipeline

A comprehensive DevSecOps CI/CD pipeline implementation using AWS services with integrated security scanning and Kubernetes deployment.

## Overview

This project demonstrates a complete DevSecOps pipeline that includes:
- **Source Control Integration** via AWS CodeStar Connections
- **Security Testing** with Trivy container image scanning
- **Container Build & Push** to Amazon ECR
- **EKS Deployment** with Falco runtime security monitoring
- **Infrastructure as Code** using CloudFormation

## Architecture

The pipeline consists of 4 main stages:
1. **Source** - GitHub integration via CodeStar Connection
2. **Test** - Security and quality testing
3. **Build** - Docker image build with Trivy security scanning
4. **Deploy** - EKS deployment with Falco security monitoring

## Security Features

### Container Security
- **Trivy** vulnerability scanning during build
- **ECR** private container registry
- **KMS** encryption for artifacts and logs

### Runtime Security
- **Falco** runtime threat detection
- **CloudWatch** integration for security monitoring

### Infrastructure Security
- **S3** bucket encryption and access logging
- **IAM** least privilege roles
- **VPC** network isolation (when deployed)

## Prerequisites

- AWS Account with appropriate permissions
- EKS cluster
- ECR repository
- GitHub repository
- CodeStar Connection to GitHub

## Quick Start

### 1. Deploy Infrastructure
```bash
aws cloudformation create-stack \
  --stack-name devsecops-pipeline \
  --template-body file://pipeline-cloudformation.yaml \
  --parameters \
    ParameterKey=CodeStarConnectionArn,ParameterValue=<your-connection-arn> \
    ParameterKey=RepositoryOwner,ParameterValue=<github-username> \
    ParameterKey=RepositoryName,ParameterValue=<repo-name> \
    ParameterKey=EKSClusterName,ParameterValue=<cluster-name> \
  --capabilities CAPABILITY_IAM
```

### 2. Configure ECR Repository
Update the ECR repository URI in `buildspec1.yaml`:
```yaml
REPOSITORY_URI=<account-id>.dkr.ecr.<region>.amazonaws.com/<repo-name>
```

### 3. Trigger Pipeline
Push code to the configured branch to automatically trigger the pipeline.

## Project Structure

```
├── app.js                          # Main application file
├── package.json                    # Node.js dependencies
├── Dockerfile                      # Container build instructions
├── index.html                      # Web interface
├── buildspec1.yaml                 # Build stage configuration
├── buildspec-deploy.yaml           # Deploy stage configuration
├── pipeline-cloudformation.yaml    # Infrastructure template
└── k8s-manifests/
    ├── falco-cloudwatch-values.yaml # Falco configuration
    └── charts/                      # Helm charts for security tools
        ├── falco/                   # Falco runtime security
        ├── falco-exporter/          # Metrics exporter
        ├── falco-talon/             # Response engine
        ├── falcosidekick/           # Alert routing
        └── k8s-metacollector/       # Metadata collection
```

## Pipeline Stages

### Source Stage
- Connects to GitHub repository
- Triggers on code changes
- Uses CodeStar Connection for secure access

### Test Stage
- Runs security and quality tests
- Validates code before build
- Configurable test suite

### Build Stage
- Builds Docker container
- Runs Trivy security scan
- Pushes to ECR if scan passes
- Generates deployment artifacts

### Deploy Stage
- Deploys to EKS cluster
- Installs Falco security monitoring
- Configures CloudWatch integration
- Verifies deployment health

## Security Monitoring

### Falco Configuration
- Runtime threat detection
- Custom rules for application security
- CloudWatch log integration
- Real-time alerting

### Monitoring Stack
- **Falco**: Runtime security monitoring
- **Falco Exporter**: Prometheus metrics
- **Falco Sidekick**: Alert routing
- **Grafana Dashboards**: Visualization

## Configuration

### Environment Variables
- `EKS_CLUSTER_NAME`: Target EKS cluster
- `AWS_DEFAULT_REGION`: Deployment region
- `REPOSITORY_URI`: ECR repository URI

### Customization
- Modify `falco-cloudwatch-values.yaml` for Falco configuration
- Update buildspec files for custom build/deploy logic
- Adjust CloudFormation parameters for infrastructure changes

## Security Tool Suppressions

This project includes configuration files to suppress known false positives and acceptable risks from various security scanning tools:

### GitLeaks Suppressions (`.gitleaksignore`)
- **Falcosidekick Values**: Suppressed hashicorp-tf-password detection in Helm chart values file
- **Reason**: False positive on configuration template, not actual credentials

### Grype Vulnerability Suppressions (`.grype.yaml`)
- **golang.org/x/oauth2 v0.8.0**: GHSA-6v2p-p543-phr9 - Acceptable risk in dependency
- **golang.org/x/net v0.37.0**: GHSA-vvgc-356p-c3xw - Low impact XSS vulnerability

### CloudFormation Security Suppressions
- **cfn_nag W11**: ECR GetAuthorizationToken requires wildcard resource permissions
- **Checkov CKV_AWS_107/111**: IAM policy exceptions for required AWS service integrations
- **Checkov CKV_AWS_21/18**: S3 bucket configuration exceptions for access logging buckets

## Troubleshooting

### Common Issues
1. **ECR Authentication**: Ensure CodeBuild has ECR permissions
2. **EKS Access**: Verify cluster access and RBAC configuration
3. **Trivy Scan Failures**: Check for critical vulnerabilities in base images
4. **Falco Deployment**: Validate Helm chart values and cluster resources

### Logs
- CodeBuild logs in CloudWatch
- EKS pod logs: `kubectl logs -n falco`
- Pipeline execution in CodePipeline console

## Contributing

1. Fork the repository
2. Create feature branch
3. Implement changes with security considerations
4. Test pipeline execution
5. Submit pull request

## License

MIT-0 - See LICENSE file for details

## Support

For issues and questions:
- Check CloudWatch logs for pipeline errors
- Review EKS cluster events
- Validate security scan results
- Ensure proper IAM permissions