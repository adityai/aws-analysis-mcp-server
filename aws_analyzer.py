import json
import boto3
from datetime import datetime, timedelta
from mcp.server.fastmcp import FastMCP
from typing import Optional, Dict, List
from concurrent.futures import ThreadPoolExecutor, as_completed

# Initialize MCP server
mcp = FastMCP("aws-resource-analyzer")

# US regions for multi-region scanning
US_REGIONS = ['us-east-1', 'us-east-2', 'us-west-1', 'us-west-2']

# Initialize AWS clients
def get_clients(region_name=None):
    region = region_name or boto3.Session().region_name or 'us-east-1'
    return {
        'lambda': boto3.client('lambda', region_name=region),
        'ec2': boto3.client('ec2', region_name=region),
        'rds': boto3.client('rds', region_name=region),
        's3': boto3.client('s3', region_name=region),
        'ecs': boto3.client('ecs', region_name=region),
        'iam': boto3.client('iam', region_name='us-east-1'),  # IAM is global
        'cloudformation': boto3.client('cloudformation', region_name=region),
        'apigateway': boto3.client('apigateway', region_name=region),
        'dynamodb': boto3.client('dynamodb', region_name=region),
        'sns': boto3.client('sns', region_name=region),
        'sqs': boto3.client('sqs', region_name=region),
        'cloudwatch': boto3.client('cloudwatch', region_name=region),
        'sts': boto3.client('sts', region_name=region),
        'ce': boto3.client('ce', region_name='us-east-1')  # Cost Explorer is global
    }

# Default clients for current region
default_clients = get_clients()

@mcp.tool()
async def analyze_all_resources_in_region(region_name: Optional[str] = None) -> str:
    """
    Analyze all AWS resources in a specific region.
    
    Args:
    - region_name: AWS region to analyze (defaults to current region)
    
    Returns comprehensive analysis of all resources in the region.
    """
    try:
        region = region_name or boto3.Session().region_name or 'us-east-1'
        clients = get_clients(region)
        
        resources = {
            'Region': region,
            'AnalysisTimestamp': datetime.utcnow().isoformat(),
            'Resources': {}
        }
        
        # Lambda Functions
        resources['Resources']['Lambda'] = await _get_lambda_resources(clients['lambda'])
        
        # EC2 Instances
        resources['Resources']['EC2'] = await _get_ec2_resources(clients['ec2'])
        
        # RDS Instances
        resources['Resources']['RDS'] = await _get_rds_resources(clients['rds'])
        
        # S3 Buckets (global but filtered by region)
        resources['Resources']['S3'] = await _get_s3_resources(clients['s3'], region)
        
        # ECS Services
        resources['Resources']['ECS'] = await _get_ecs_resources(clients['ecs'])
        
        # DynamoDB Tables
        resources['Resources']['DynamoDB'] = await _get_dynamodb_resources(clients['dynamodb'])
        
        # API Gateway
        resources['Resources']['APIGateway'] = await _get_apigateway_resources(clients['apigateway'])
        
        # SNS Topics
        resources['Resources']['SNS'] = await _get_sns_resources(clients['sns'])
        
        # SQS Queues
        resources['Resources']['SQS'] = await _get_sqs_resources(clients['sqs'])
        
        # CloudFormation Stacks
        resources['Resources']['CloudFormation'] = await _get_cloudformation_resources(clients['cloudformation'])
        
        # ElastiCache Clusters
        resources['Resources']['ElastiCache'] = await _get_elasticache_resources(clients)
        
        # Elasticsearch/OpenSearch
        resources['Resources']['OpenSearch'] = await _get_opensearch_resources(clients)
        
        # ELB/ALB/NLB
        resources['Resources']['LoadBalancers'] = await _get_loadbalancer_resources(clients)
        
        # Route53 Hosted Zones
        resources['Resources']['Route53'] = await _get_route53_resources(clients)
        
        # VPC Resources
        resources['Resources']['VPC'] = await _get_vpc_resources(clients['ec2'])
        
        # IAM Resources
        resources['Resources']['IAM'] = await _get_iam_resources(clients['iam'])
        
        # Calculate totals
        total_resources = sum(len(service.get('Items', [])) for service in resources['Resources'].values())
        resources['Summary'] = {
            'TotalResources': total_resources,
            'ServiceBreakdown': {service: len(data.get('Items', [])) for service, data in resources['Resources'].items()}
        }
        
        return json.dumps(resources, indent=2, default=str)
    except Exception as e:
        return f"Error analyzing resources in region {region_name}: {str(e)}"

@mcp.tool()
async def analyze_all_resources_all_us_regions() -> str:
    """
    Analyze all AWS resources across all US regions.
    
    Returns comprehensive analysis of all resources in all US regions.
    """
    try:
        all_results = []
        total_resources = 0
        
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {executor.submit(_analyze_region_resources, region): region for region in US_REGIONS}
            
            for future in as_completed(futures):
                region = futures[future]
                try:
                    result = future.result()
                    all_results.append(result)
                    total_resources += result.get('Summary', {}).get('TotalResources', 0)
                except Exception as e:
                    all_results.append({
                        'Region': region,
                        'Error': f"Failed to analyze region: {str(e)}",
                        'Summary': {'TotalResources': 0}
                    })
        
        summary = {
            'ScanType': 'All US Regions',
            'TotalResourcesAllRegions': total_resources,
            'RegionResults': all_results,
            'AnalysisTimestamp': datetime.utcnow().isoformat()
        }
        
        return json.dumps(summary, indent=2, default=str)
    except Exception as e:
        return f"Error analyzing all US regions: {str(e)}"

def _analyze_region_resources(region: str) -> Dict:
    """Helper function to analyze resources in a single region."""
    try:
        clients = get_clients(region)
        
        resources = {
            'Region': region,
            'Resources': {}
        }
        
        # Analyze each service
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            resources['Resources']['Lambda'] = loop.run_until_complete(_get_lambda_resources(clients['lambda']))
            resources['Resources']['EC2'] = loop.run_until_complete(_get_ec2_resources(clients['ec2']))
            resources['Resources']['RDS'] = loop.run_until_complete(_get_rds_resources(clients['rds']))
            resources['Resources']['S3'] = loop.run_until_complete(_get_s3_resources(clients['s3'], region))
            resources['Resources']['ECS'] = loop.run_until_complete(_get_ecs_resources(clients['ecs']))
            resources['Resources']['DynamoDB'] = loop.run_until_complete(_get_dynamodb_resources(clients['dynamodb']))
            resources['Resources']['APIGateway'] = loop.run_until_complete(_get_apigateway_resources(clients['apigateway']))
            resources['Resources']['SNS'] = loop.run_until_complete(_get_sns_resources(clients['sns']))
            resources['Resources']['SQS'] = loop.run_until_complete(_get_sqs_resources(clients['sqs']))
            resources['Resources']['CloudFormation'] = loop.run_until_complete(_get_cloudformation_resources(clients['cloudformation']))
            resources['Resources']['ElastiCache'] = loop.run_until_complete(_get_elasticache_resources(clients))
            resources['Resources']['OpenSearch'] = loop.run_until_complete(_get_opensearch_resources(clients))
            resources['Resources']['LoadBalancers'] = loop.run_until_complete(_get_loadbalancer_resources(clients))
            resources['Resources']['Route53'] = loop.run_until_complete(_get_route53_resources(clients))
            resources['Resources']['VPC'] = loop.run_until_complete(_get_vpc_resources(clients['ec2']))
            resources['Resources']['IAM'] = loop.run_until_complete(_get_iam_resources(clients['iam']))
        finally:
            loop.close()
        
        # Calculate totals
        total_resources = sum(len(service.get('Items', [])) for service in resources['Resources'].values())
        resources['Summary'] = {
            'TotalResources': total_resources,
            'ServiceBreakdown': {service: len(data.get('Items', [])) for service, data in resources['Resources'].items()}
        }
        
        return resources
    except Exception as e:
        return {
            'Region': region,
            'Error': str(e),
            'Summary': {'TotalResources': 0}
        }

# Resource discovery functions
async def _get_lambda_resources(client) -> Dict:
    try:
        functions = []
        paginator = client.get_paginator('list_functions')
        for page in paginator.paginate():
            for func in page['Functions']:
                functions.append({
                    'Name': func['FunctionName'],
                    'Runtime': func.get('Runtime', 'N/A'),
                    'Memory': func['MemorySize'],
                    'Timeout': func['Timeout'],
                    'CodeSize': func['CodeSize'],
                    'LastModified': func['LastModified']
                })
        return {'Count': len(functions), 'Items': functions}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_ec2_resources(client) -> Dict:
    try:
        instances = []
        paginator = client.get_paginator('describe_instances')
        for page in paginator.paginate():
            for reservation in page['Reservations']:
                for instance in reservation['Instances']:
                    instances.append({
                        'InstanceId': instance['InstanceId'],
                        'InstanceType': instance['InstanceType'],
                        'State': instance['State']['Name'],
                        'LaunchTime': instance.get('LaunchTime'),
                        'Platform': instance.get('Platform', 'Linux')
                    })
        return {'Count': len(instances), 'Items': instances}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_rds_resources(client) -> Dict:
    try:
        instances = []
        paginator = client.get_paginator('describe_db_instances')
        for page in paginator.paginate():
            for db in page['DBInstances']:
                instances.append({
                    'DBInstanceIdentifier': db['DBInstanceIdentifier'],
                    'DBInstanceClass': db['DBInstanceClass'],
                    'Engine': db['Engine'],
                    'DBInstanceStatus': db['DBInstanceStatus'],
                    'AllocatedStorage': db.get('AllocatedStorage')
                })
        return {'Count': len(instances), 'Items': instances}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_s3_resources(client, region) -> Dict:
    try:
        buckets = []
        response = client.list_buckets()
        for bucket in response['Buckets']:
            try:
                location = client.get_bucket_location(Bucket=bucket['Name'])
                bucket_region = location['LocationConstraint'] or 'us-east-1'
                if bucket_region == region:
                    buckets.append({
                        'Name': bucket['Name'],
                        'CreationDate': bucket['CreationDate'],
                        'Region': bucket_region
                    })
            except:
                pass
        return {'Count': len(buckets), 'Items': buckets}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_ecs_resources(client) -> Dict:
    try:
        services = []
        clusters = client.list_clusters()['clusterArns']
        for cluster in clusters:
            cluster_services = client.list_services(cluster=cluster)['serviceArns']
            for service_arn in cluster_services:
                service_name = service_arn.split('/')[-1]
                services.append({
                    'ServiceName': service_name,
                    'ClusterArn': cluster,
                    'ServiceArn': service_arn
                })
        return {'Count': len(services), 'Items': services}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_dynamodb_resources(client) -> Dict:
    try:
        tables = []
        paginator = client.get_paginator('list_tables')
        for page in paginator.paginate():
            for table_name in page['TableNames']:
                tables.append({'TableName': table_name})
        return {'Count': len(tables), 'Items': tables}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_apigateway_resources(client) -> Dict:
    try:
        apis = []
        paginator = client.get_paginator('get_rest_apis')
        for page in paginator.paginate():
            for api in page['items']:
                apis.append({
                    'Id': api['id'],
                    'Name': api['name'],
                    'CreatedDate': api.get('createdDate')
                })
        return {'Count': len(apis), 'Items': apis}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_sns_resources(client) -> Dict:
    try:
        topics = []
        paginator = client.get_paginator('list_topics')
        for page in paginator.paginate():
            for topic in page['Topics']:
                topics.append({'TopicArn': topic['TopicArn']})
        return {'Count': len(topics), 'Items': topics}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_sqs_resources(client) -> Dict:
    try:
        queues = []
        response = client.list_queues()
        for queue_url in response.get('QueueUrls', []):
            queues.append({'QueueUrl': queue_url})
        return {'Count': len(queues), 'Items': queues}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_cloudformation_resources(client) -> Dict:
    try:
        stacks = []
        paginator = client.get_paginator('list_stacks')
        for page in paginator.paginate():
            for stack in page['StackSummaries']:
                if stack['StackStatus'] != 'DELETE_COMPLETE':
                    stacks.append({
                        'StackName': stack['StackName'],
                        'StackStatus': stack['StackStatus'],
                        'CreationTime': stack['CreationTime']
                    })
        return {'Count': len(stacks), 'Items': stacks}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_elasticache_resources(clients) -> Dict:
    try:
        clusters = []
        client = boto3.client('elasticache', region_name=clients['ec2'].meta.region_name)
        response = client.describe_cache_clusters()
        for cluster in response['CacheClusters']:
            clusters.append({
                'CacheClusterId': cluster['CacheClusterId'],
                'CacheNodeType': cluster['CacheNodeType'],
                'Engine': cluster['Engine'],
                'CacheClusterStatus': cluster['CacheClusterStatus']
            })
        return {'Count': len(clusters), 'Items': clusters}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_opensearch_resources(clients) -> Dict:
    try:
        domains = []
        client = boto3.client('opensearch', region_name=clients['ec2'].meta.region_name)
        response = client.list_domain_names()
        for domain in response['DomainNames']:
            domains.append({
                'DomainName': domain['DomainName'],
                'EngineType': domain.get('EngineType', 'OpenSearch')
            })
        return {'Count': len(domains), 'Items': domains}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_loadbalancer_resources(clients) -> Dict:
    try:
        load_balancers = []
        # ELBv2 (ALB/NLB)
        elbv2_client = boto3.client('elbv2', region_name=clients['ec2'].meta.region_name)
        response = elbv2_client.describe_load_balancers()
        for lb in response['LoadBalancers']:
            load_balancers.append({
                'LoadBalancerName': lb['LoadBalancerName'],
                'Type': lb['Type'],
                'State': lb['State']['Code'],
                'Scheme': lb['Scheme']
            })
        
        # Classic ELB
        elb_client = boto3.client('elb', region_name=clients['ec2'].meta.region_name)
        response = elb_client.describe_load_balancers()
        for lb in response['LoadBalancerDescriptions']:
            load_balancers.append({
                'LoadBalancerName': lb['LoadBalancerName'],
                'Type': 'classic',
                'Scheme': lb['Scheme']
            })
        
        return {'Count': len(load_balancers), 'Items': load_balancers}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_route53_resources(clients) -> Dict:
    try:
        hosted_zones = []
        client = boto3.client('route53', region_name=clients['ec2'].meta.region_name)
        response = client.list_hosted_zones()
        for zone in response['HostedZones']:
            hosted_zones.append({
                'Id': zone['Id'],
                'Name': zone['Name'],
                'ResourceRecordSetCount': zone['ResourceRecordSetCount']
            })
        return {'Count': len(hosted_zones), 'Items': hosted_zones}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_vpc_resources(client) -> Dict:
    try:
        vpcs = []
        response = client.describe_vpcs()
        for vpc in response['Vpcs']:
            vpcs.append({
                'VpcId': vpc['VpcId'],
                'CidrBlock': vpc['CidrBlock'],
                'State': vpc['State'],
                'IsDefault': vpc['IsDefault']
            })
        return {'Count': len(vpcs), 'Items': vpcs}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

async def _get_iam_resources(client) -> Dict:
    try:
        resources = {'Users': [], 'Roles': [], 'Policies': []}
        
        # Users
        paginator = client.get_paginator('list_users')
        for page in paginator.paginate():
            for user in page['Users']:
                resources['Users'].append({
                    'UserName': user['UserName'],
                    'CreateDate': user['CreateDate']
                })
        
        # Roles
        paginator = client.get_paginator('list_roles')
        for page in paginator.paginate():
            for role in page['Roles']:
                resources['Roles'].append({
                    'RoleName': role['RoleName'],
                    'CreateDate': role['CreateDate']
                })
        
        # Policies
        paginator = client.get_paginator('list_policies')
        for page in paginator.paginate(Scope='Local'):
            for policy in page['Policies']:
                resources['Policies'].append({
                    'PolicyName': policy['PolicyName'],
                    'CreateDate': policy['CreateDate']
                })
        
        total_count = len(resources['Users']) + len(resources['Roles']) + len(resources['Policies'])
        return {'Count': total_count, 'Items': resources}
    except Exception as e:
        return {'Count': 0, 'Items': [], 'Error': str(e)}

@mcp.tool()
async def analyze_billing_and_usage() -> str:
    """
    Analyze AWS billing and usage across all services.
    
    Returns comprehensive cost analysis and usage patterns.
    """
    try:
        ce_client = boto3.client('ce', region_name='us-east-1')
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=30)
        
        # Get cost by service
        cost_response = ce_client.get_cost_and_usage(
            TimePeriod={
                'Start': start_time.strftime('%Y-%m-%d'),
                'End': end_time.strftime('%Y-%m-%d')
            },
            Granularity='MONTHLY',
            Metrics=['UnblendedCost', 'UsageQuantity'],
            GroupBy=[{'Type': 'DIMENSION', 'Key': 'SERVICE'}]
        )
        
        # Get usage by service
        usage_response = ce_client.get_dimension_values(
            TimePeriod={
                'Start': start_time.strftime('%Y-%m-%d'),
                'End': end_time.strftime('%Y-%m-%d')
            },
            Dimension='SERVICE'
        )
        
        services_cost = []
        total_cost = 0
        
        for result in cost_response['ResultsByTime']:
            for group in result['Groups']:
                service = group['Keys'][0]
                cost = float(group['Metrics']['UnblendedCost']['Amount'])
                usage = float(group['Metrics']['UsageQuantity']['Amount'])
                
                if cost > 0:
                    services_cost.append({
                        'Service': service,
                        'Cost': f"${cost:.2f}",
                        'Usage': usage
                    })
                    total_cost += cost
        
        # Sort by cost
        services_cost.sort(key=lambda x: float(x['Cost'][1:]), reverse=True)
        
        billing_analysis = {
            'Period': f"{start_time.strftime('%Y-%m-%d')} to {end_time.strftime('%Y-%m-%d')}",
            'TotalCost': f"${total_cost:.2f}",
            'ServiceBreakdown': services_cost[:10],  # Top 10 services
            'CostOptimizationSuggestions': [
                'Review unused EC2 instances and stop/terminate them',
                'Delete unattached EBS volumes',
                'Use Reserved Instances for predictable workloads',
                'Enable S3 lifecycle policies for old data',
                'Review and delete unused Load Balancers'
            ]
        }
        
        return json.dumps(billing_analysis, indent=2, default=str)
    except Exception as e:
        return f"Error analyzing billing: {str(e)}"

@mcp.tool()
async def analyze_security_issues() -> str:
    """
    Analyze AWS resources for security issues and provide remediation suggestions.
    
    Returns security findings and recommendations.
    """
    try:
        region = boto3.Session().region_name or 'us-east-1'
        clients = get_clients(region)
        
        security_issues = {
            'Region': region,
            'AnalysisTimestamp': datetime.utcnow().isoformat(),
            'SecurityFindings': []
        }
        
        # Check EC2 security groups
        ec2_issues = await _check_ec2_security(clients['ec2'])
        security_issues['SecurityFindings'].extend(ec2_issues)
        
        # Check S3 bucket security
        s3_issues = await _check_s3_security(clients['s3'])
        security_issues['SecurityFindings'].extend(s3_issues)
        
        # Check IAM security
        iam_issues = await _check_iam_security(clients['iam'])
        security_issues['SecurityFindings'].extend(iam_issues)
        
        # Check RDS security
        rds_issues = await _check_rds_security(clients['rds'])
        security_issues['SecurityFindings'].extend(rds_issues)
        
        security_issues['Summary'] = {
            'TotalIssues': len(security_issues['SecurityFindings']),
            'CriticalIssues': len([i for i in security_issues['SecurityFindings'] if i['Severity'] == 'Critical']),
            'HighIssues': len([i for i in security_issues['SecurityFindings'] if i['Severity'] == 'High'])
        }
        
        return json.dumps(security_issues, indent=2, default=str)
    except Exception as e:
        return f"Error analyzing security: {str(e)}"

# Security check functions
async def _check_ec2_security(client) -> List[Dict]:
    issues = []
    try:
        # Check security groups for overly permissive rules
        response = client.describe_security_groups()
        for sg in response['SecurityGroups']:
            for rule in sg.get('IpPermissions', []):
                for ip_range in rule.get('IpRanges', []):
                    if ip_range.get('CidrIp') == '0.0.0.0/0':
                        issues.append({
                            'ResourceType': 'SecurityGroup',
                            'ResourceId': sg['GroupId'],
                            'Issue': 'Security group allows access from 0.0.0.0/0',
                            'Severity': 'High',
                            'Remediation': f'Restrict access in security group {sg["GroupId"]} to specific IP ranges'
                        })
        
        # Check for instances without encryption
        response = client.describe_instances()
        for reservation in response['Reservations']:
            for instance in reservation['Instances']:
                if instance['State']['Name'] == 'running':
                    for bdm in instance.get('BlockDeviceMappings', []):
                        if not bdm.get('Ebs', {}).get('Encrypted', False):
                            issues.append({
                                'ResourceType': 'EC2Instance',
                                'ResourceId': instance['InstanceId'],
                                'Issue': 'EBS volume not encrypted',
                                'Severity': 'Medium',
                                'Remediation': f'Enable encryption for EBS volumes on instance {instance["InstanceId"]}'
                            })
    except Exception as e:
        issues.append({'Error': f'EC2 security check failed: {str(e)}'})
    return issues

async def _check_s3_security(client) -> List[Dict]:
    issues = []
    try:
        response = client.list_buckets()
        for bucket in response['Buckets']:
            bucket_name = bucket['Name']
            
            # Check bucket encryption
            try:
                client.get_bucket_encryption(Bucket=bucket_name)
            except client.exceptions.ClientError:
                issues.append({
                    'ResourceType': 'S3Bucket',
                    'ResourceId': bucket_name,
                    'Issue': 'Bucket encryption not enabled',
                    'Severity': 'High',
                    'Remediation': f'Enable server-side encryption for bucket {bucket_name}'
                })
            
            # Check public access
            try:
                acl = client.get_bucket_acl(Bucket=bucket_name)
                for grant in acl['Grants']:
                    if grant['Grantee'].get('URI') == 'http://acs.amazonaws.com/groups/global/AllUsers':
                        issues.append({
                            'ResourceType': 'S3Bucket',
                            'ResourceId': bucket_name,
                            'Issue': 'Bucket has public read access',
                            'Severity': 'Critical',
                            'Remediation': f'Remove public access from bucket {bucket_name}'
                        })
            except:
                pass
    except Exception as e:
        issues.append({'Error': f'S3 security check failed: {str(e)}'})
    return issues

async def _check_iam_security(client) -> List[Dict]:
    issues = []
    try:
        # Check for users with admin policies
        response = client.list_users()
        for user in response['Users']:
            user_policies = client.list_attached_user_policies(UserName=user['UserName'])
            for policy in user_policies['AttachedPolicies']:
                if 'Admin' in policy['PolicyName'] or policy['PolicyArn'].endswith('AdministratorAccess'):
                    issues.append({
                        'ResourceType': 'IAMUser',
                        'ResourceId': user['UserName'],
                        'Issue': 'User has administrative privileges',
                        'Severity': 'High',
                        'Remediation': f'Review and restrict permissions for user {user["UserName"]}'
                    })
        
        # Check for old access keys
        for user in response['Users']:
            try:
                keys = client.list_access_keys(UserName=user['UserName'])
                for key in keys['AccessKeyMetadata']:
                    age = datetime.utcnow().replace(tzinfo=None) - key['CreateDate'].replace(tzinfo=None)
                    if age.days > 90:
                        issues.append({
                            'ResourceType': 'IAMAccessKey',
                            'ResourceId': key['AccessKeyId'],
                            'Issue': f'Access key is {age.days} days old',
                            'Severity': 'Medium',
                            'Remediation': f'Rotate access key {key["AccessKeyId"]} for user {user["UserName"]}'
                        })
            except:
                pass
    except Exception as e:
        issues.append({'Error': f'IAM security check failed: {str(e)}'})
    return issues

async def _check_rds_security(client) -> List[Dict]:
    issues = []
    try:
        response = client.describe_db_instances()
        for db in response['DBInstances']:
            # Check encryption
            if not db.get('StorageEncrypted', False):
                issues.append({
                    'ResourceType': 'RDSInstance',
                    'ResourceId': db['DBInstanceIdentifier'],
                    'Issue': 'Database storage not encrypted',
                    'Severity': 'High',
                    'Remediation': f'Enable encryption for RDS instance {db["DBInstanceIdentifier"]}'
                })
            
            # Check public accessibility
            if db.get('PubliclyAccessible', False):
                issues.append({
                    'ResourceType': 'RDSInstance',
                    'ResourceId': db['DBInstanceIdentifier'],
                    'Issue': 'Database is publicly accessible',
                    'Severity': 'Critical',
                    'Remediation': f'Disable public access for RDS instance {db["DBInstanceIdentifier"]}'
                })
    except Exception as e:
        issues.append({'Error': f'RDS security check failed: {str(e)}'})
    return issues

@mcp.tool()
async def get_current_region_info() -> str:
    """
    Get information about the current AWS region being used by the clients.
    This helps debug region-related issues when Lambda functions aren't found.
    """
    try:
        session = boto3.Session()
        current_region = session.region_name
        available_regions = session.get_available_regions('lambda')
        
        # Get account info to confirm connectivity
        account_id = default_clients['sts'].get_caller_identity()['Account']
        
        region_info = {
            'CurrentRegion': current_region or 'Not set (using default)',
            'AccountID': account_id,
            'LambdaClientRegion': default_clients['lambda'].meta.region_name,
            'AvailableLambdaRegions': available_regions,
            'Suggestion': 'If no functions found, try setting AWS_DEFAULT_REGION environment variable or check if functions exist in a different region'
        }
        
        return json.dumps(region_info, indent=2, default=str)
    except Exception as e:
        return f"Error getting region information: {str(e)}"





# Run the server with stdio transport
if __name__ == "__main__":
    mcp.run(transport='stdio')

