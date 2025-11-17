# IAM User Setup for AWS MCP Server

## Create IAM User with Required Permissions

### Step 1: Create IAM Policy

1. **Login to AWS Console** → Navigate to **IAM** → **Policies**
2. **Click "Create Policy"** → Select **JSON** tab
3. **Copy and paste** the contents of `iam-policy.json`
4. **Name the policy**: `AWSMCPServerPolicy`
5. **Add description**: "Policy for AWS MCP Server resource analysis"
6. **Click "Create Policy"**

### Step 2: Create IAM User

1. **Navigate to IAM** → **Users** → **Create User**
2. **Username**: `aws-mcp-server-user`
3. **Access type**: Select **Programmatic access**
4. **Attach policy**: Search and select `AWSMCPServerPolicy`
5. **Click "Create User"**

### Step 3: Save Credentials

**Important**: Save the Access Key ID and Secret Access Key immediately - they won't be shown again.

```bash
# Set environment variables
export AWS_ACCESS_KEY_ID=AKIA...
export AWS_SECRET_ACCESS_KEY=...
export AWS_DEFAULT_REGION=us-east-1
```

### Step 4: Test Access

```bash
# Verify credentials work
aws sts get-caller-identity

# Test MCP server
python test_analyzer.py
```

## Alternative: Use AWS CLI Profile

```bash
# Configure named profile
aws configure --profile mcp-server
# Enter the Access Key ID and Secret when prompted

# Use profile with MCP server
export AWS_PROFILE=mcp-server
```

## Security Best Practices

- **Rotate keys regularly** (every 90 days)
- **Use least privilege** - only grant necessary permissions
- **Monitor usage** via CloudTrail
- **Delete unused access keys**

## Troubleshooting

**Access Denied Errors**: Ensure the policy is attached to the user and all required permissions are included.

**Region Issues**: Some services (IAM, Cost Explorer) are global - ensure proper region configuration.