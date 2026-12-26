# AWS Resource Analyzer MCP Server

A comprehensive Model Context Protocol (MCP) server that provides AWS resource analysis, monitoring, billing analysis, and security assessment tools for Claude Desktop and GitHub Copilot across all major AWS services.

## Features

- **Comprehensive Resource Discovery**: Analyze all AWS resources in a region or across all US regions
- **Multi-Service Support**: EC2, Lambda, RDS, S3, ECS, DynamoDB, API Gateway, SNS, SQS, CloudFormation, ElastiCache, OpenSearch, Load Balancers, Route53, VPC, IAM
- **Billing & Usage Analysis**: Comprehensive cost analysis and usage patterns across all services
- **Security Analysis**: Automated security issue detection with remediation suggestions
- **Multi-Region Support**: Scan resources across all US regions with parallel processing

## Prerequisites

- Docker OR Python 3.8+
- AWS credentials for the MCP server IAM user (see `iam-policy.json` and `setup-iam-user.md`)
- Claude Desktop application OR GitHub Copilot

## Installation

### Option A: Docker (Recommended)

#### 1. Clone the Repository
```bash
git clone https://github.com/your-repo/aws-analysis-mcp-server.git
cd aws-analysis-mcp-server
```

#### 2. Build the Docker Image
```bash
docker build -t aws-mcp-server .
```

#### 3. Run the Container
Pass AWS credentials as environment variables:
```bash
docker run --rm -i \
  -e AWS_ACCESS_KEY_ID=your_access_key \
  -e AWS_SECRET_ACCESS_KEY=your_secret_key \
  -e AWS_DEFAULT_REGION=us-east-1 \
  aws-mcp-server
```

Or mount your local AWS credentials file:
```bash
docker run --rm -i \
  -v ~/.aws:/root/.aws:ro \
  -e AWS_PROFILE=default \
  -e AWS_DEFAULT_REGION=us-east-1 \
  aws-mcp-server
```

> **Note:** The `-i` flag is required — the MCP server communicates over stdio.

### Option B: Local Python

#### 1. Clone and Setup
```bash
git clone https://github.com/your-repo/aws-analysis-mcp-server.git
cd aws-analysis-mcp-server

# Create virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### 2. Configure AWS Credentials

**Option 1: AWS CLI**
```bash
aws configure
```

**Option 2: Environment Variables**
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

**Option 3: AWS Profile**
```bash
export AWS_PROFILE=your-profile-name
```

#### 3. Test Installation
```bash
python test_analyzer.py
```

## Integration Setup

### Claude Desktop Integration

1. **Locate Claude Desktop config file:**
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
   - **Linux**: `~/.config/Claude/claude_desktop_config.json`

2. **Add MCP server configuration:**

   **Using Docker:**
   ```json
   {
     "mcpServers": {
       "aws-resource-analyzer": {
         "command": "docker",
         "args": [
           "run", "--rm", "-i",
           "-e", "AWS_ACCESS_KEY_ID",
           "-e", "AWS_SECRET_ACCESS_KEY",
           "-e", "AWS_DEFAULT_REGION",
           "aws-mcp-server"
         ],
         "env": {
           "AWS_ACCESS_KEY_ID": "your_access_key",
           "AWS_SECRET_ACCESS_KEY": "your_secret_key",
           "AWS_DEFAULT_REGION": "us-east-1"
         }
       }
     }
   }
   ```

   **Using local Python:**
   ```json
   {
     "mcpServers": {
       "aws-resource-analyzer": {
         "command": "python",
         "args": ["/absolute/path/to/aws-analysis-mcp-server/aws_analyzer.py"],
         "env": {
           "AWS_DEFAULT_REGION": "us-east-1",
           "AWS_PROFILE": "default"
         }
       }
     }
   }
   ```

3. **Restart Claude Desktop**

4. **Verify connection:** Look for the 🔌 icon in Claude Desktop indicating MCP server connection

### GitHub Copilot Integration

1. **Install MCP extension for VS Code:**
```bash
code --install-extension modelcontextprotocol.mcp
```

2. **Configure VS Code settings.json:**

   **Using Docker:**
   ```json
   {
     "mcp.servers": {
       "aws-resource-analyzer": {
         "command": "docker",
         "args": [
           "run", "--rm", "-i",
           "-e", "AWS_ACCESS_KEY_ID",
           "-e", "AWS_SECRET_ACCESS_KEY",
           "-e", "AWS_DEFAULT_REGION",
           "aws-mcp-server"
         ],
         "env": {
           "AWS_ACCESS_KEY_ID": "your_access_key",
           "AWS_SECRET_ACCESS_KEY": "your_secret_key",
           "AWS_DEFAULT_REGION": "us-east-1"
         }
       }
     }
   }
   ```

   **Using local Python:**
   ```json
   {
     "mcp.servers": {
       "aws-resource-analyzer": {
         "command": "python",
         "args": ["/absolute/path/to/aws-analysis-mcp-server/aws_analyzer.py"],
         "env": {
           "AWS_DEFAULT_REGION": "us-east-1",
           "AWS_PROFILE": "default"
         }
       }
     }
   }
   ```

3. **Restart VS Code**

4. **Access via Copilot Chat:** Use `@aws-resource-analyzer` in Copilot Chat

## Available Tools

### Resource Analysis Tools

#### `analyze_all_resources_in_region(region_name=None)`
Analyzes all AWS resources in a specific region across multiple services:
- EC2 instances
- Lambda functions
- RDS databases
- S3 buckets
- ECS services
- DynamoDB tables
- API Gateway APIs
- SNS topics
- SQS queues
- CloudFormation stacks
- ElastiCache clusters
- OpenSearch domains
- Load Balancers (ALB/NLB/Classic)
- Route53 hosted zones
- VPC resources
- IAM users, roles, and policies

#### `analyze_all_resources_all_us_regions()`
Performs comprehensive resource analysis across all US regions with parallel processing for optimal performance.

### Billing & Usage Tools

#### `analyze_billing_and_usage()`
Analyzes AWS billing and usage patterns across all services:
- Cost breakdown by service
- Usage metrics and trends
- Cost optimization recommendations

### Security Analysis Tools

#### `analyze_security_issues()`
Performs comprehensive security analysis across AWS resources:
- EC2 security group misconfigurations
- S3 bucket security issues (encryption, public access)
- IAM security risks (admin privileges, old access keys)
- RDS security problems (encryption, public access)
- Provides specific remediation steps for each issue

### Utility Tools

#### `get_current_region_info()`
Shows current AWS region configuration and debugging information.

## Available Prompts

### Resource Analysis Prompts

#### Single Region Analysis
- "Analyze all AWS resources in us-east-1"
- "Show me all resources in us-west-2"
- "What resources do I have in my current region?"
- "List all resources in the Virginia region"

#### Multi-Region Analysis
- "Analyze all resources across all US regions"
- "Show me resources in all US regions"
- "Scan every US region for resources"
- "Give me a complete US infrastructure overview"

#### Service-Specific Queries
- "What EC2 instances are running?"
- "List all my S3 buckets"
- "Show me DynamoDB tables"
- "What Lambda functions do I have?"
- "List RDS databases"
- "Show ECS services and clusters"
- "What API Gateway APIs exist?"
- "List SNS topics and SQS queues"
- "Show CloudFormation stacks"
- "What ElastiCache clusters are running?"
- "List OpenSearch domains"
- "Show all load balancers"
- "What Route53 hosted zones do I have?"
- "List VPCs and subnets"
- "Show IAM users, roles, and policies"

### Billing & Cost Analysis Prompts

#### Cost Overview
- "Analyze my AWS billing and usage"
- "Show me my AWS costs for the last 30 days"
- "What are my top spending AWS services?"
- "Break down my AWS bill by service"

#### Cost Optimization
- "What are my cost optimization opportunities?"
- "How can I reduce my AWS costs?"
- "Show me cost optimization recommendations"
- "What unused resources are costing me money?"

#### Usage Analysis
- "Show my AWS usage patterns"
- "What services am I using the most?"
- "Analyze my resource utilization"

### Security Analysis Prompts

#### General Security
- "Analyze my AWS security issues"
- "Check for security misconfigurations"
- "What security issues need immediate attention?"
- "Perform a security audit of my AWS account"
- "Show me all security vulnerabilities"

#### Service-Specific Security
- "Check EC2 security group configurations"
- "Analyze S3 bucket security settings"
- "Review IAM security policies"
- "Check RDS database security"
- "What security groups allow public access?"
- "Are my S3 buckets encrypted?"
- "Do I have any publicly accessible databases?"
- "Show me users with admin privileges"
- "Check for old access keys"

#### Security Remediation
- "How do I fix security issue X?"
- "What are the remediation steps for this vulnerability?"
- "Show me how to secure my S3 buckets"
- "How do I restrict security group access?"

### Utility & Information Prompts

#### Region Information
- "What region am I currently using?"
- "Show me my current AWS region configuration"
- "What regions are available for Lambda?"

#### Account Information
- "What's my AWS account ID?"
- "Show me my account information"

### Combined Analysis Prompts

#### Comprehensive Reports
- "Give me a complete AWS infrastructure report"
- "Analyze everything: resources, costs, and security"
- "Show me a full AWS account overview"
- "Generate a comprehensive AWS audit report"

#### Specific Combinations
- "Show me EC2 costs and security issues"
- "Analyze S3 usage and security"
- "Review RDS costs and configurations"
- "Check Lambda functions and their costs"

### Example Conversation Starters

#### For New Users
- "I'm new to AWS, show me what I have"
- "Help me understand my AWS infrastructure"
- "What should I know about my AWS setup?"

#### For Cost Management
- "My AWS bill is high, help me understand why"
- "I want to optimize my AWS costs"
- "Show me where I'm spending the most money"

#### For Security Audits
- "I need to improve my AWS security"
- "Help me find security vulnerabilities"
- "What security best practices am I missing?"

#### For Compliance
- "Check my AWS setup for compliance issues"
- "What security standards am I not meeting?"
- "Help me prepare for a security audit"

## Usage Tips

- **Be specific**: Instead of "show resources", use "show EC2 instances in us-east-1"
- **Combine requests**: "Analyze costs and security for S3 buckets"
- **Ask for explanations**: "Explain why this security issue is critical"
- **Request remediation**: "How do I fix this security vulnerability?"
- **Use natural language**: The MCP server understands conversational prompts

## Required AWS Permissions

The MCP server requires the following AWS permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "lambda:ListFunctions",
        "ec2:DescribeInstances",
        "ec2:DescribeVpcs",
        "ec2:DescribeSecurityGroups",
        "rds:DescribeDBInstances",
        "s3:ListAllMyBuckets",
        "s3:GetBucketLocation",
        "s3:GetBucketEncryption",
        "s3:GetBucketAcl",
        "ecs:ListClusters",
        "ecs:ListServices",
        "dynamodb:ListTables",
        "apigateway:GET",
        "sns:ListTopics",
        "sqs:ListQueues",
        "cloudformation:ListStacks",
        "elasticache:DescribeCacheClusters",
        "es:ListDomainNames",
        "elasticloadbalancing:DescribeLoadBalancers",
        "route53:ListHostedZones",
        "iam:ListUsers",
        "iam:ListRoles",
        "iam:ListPolicies",
        "iam:ListAttachedUserPolicies",
        "iam:ListAccessKeys",
        "ce:GetCostAndUsage",
        "ce:GetDimensionValues",
        "sts:GetCallerIdentity"
      ],
      "Resource": "*"
    }
  ]
}
```

## Troubleshooting

### Common Issues

**MCP Server Not Connecting**
- Verify the absolute path in configuration file
- Check Python virtual environment activation
- Restart Claude Desktop/VS Code after configuration changes
- Look for error messages in application logs

**AWS Permission Errors**
- Ensure AWS credentials have required permissions (see above)
- Test AWS CLI access: `aws sts get-caller-identity`
- Check AWS region configuration

**No Resources Found**
- Verify you're in the correct AWS region
- Use `get_current_region_info()` to check configuration
- Ensure resources exist in the specified region

**Billing Analysis Fails**
- Cost Explorer must be enabled in AWS Console
- Billing permissions required for root/admin users
- Some billing data may take 24-48 hours to appear

### Debug Commands

**Docker:**
```bash
# Verify the image was built
docker images aws-mcp-server

# Test AWS credentials inside the container
docker run --rm \
  -e AWS_ACCESS_KEY_ID=your_access_key \
  -e AWS_SECRET_ACCESS_KEY=your_secret_key \
  -e AWS_DEFAULT_REGION=us-east-1 \
  --entrypoint python aws-mcp-server \
  -c "import boto3; print(boto3.client('sts').get_caller_identity())"

# View container logs
docker logs $(docker ps -lq)
```

**Local Python:**
```bash
# Test AWS connectivity
aws sts get-caller-identity

# Test MCP server directly
python aws_analyzer.py

# Run test suite
python test_analyzer.py

# Check Python dependencies
pip list | grep -E "boto3|mcp"
```

### Getting Help

1. **Check logs**: Look for error messages in Claude Desktop/VS Code console
2. **Test individually**: Run `python test_analyzer.py` to isolate issues
3. **Verify permissions**: Ensure all required AWS permissions are granted
4. **Update dependencies**: `pip install --upgrade boto3 mcp`

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

MIT License - see LICENSE file for details