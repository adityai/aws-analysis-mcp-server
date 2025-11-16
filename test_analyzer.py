#!/usr/bin/env python3
"""
Test script for AWS Resource Analyzer MCP Server
"""

import asyncio
import json
from aws_analyzer import (
    analyze_all_resources_in_region,
    analyze_all_resources_all_us_regions,
    analyze_billing_and_usage,
    analyze_security_issues,
    get_current_region_info
)

async def test_resource_analysis():
    """Test the enhanced resource analysis functionality."""
    
    print("=== AWS Resource Analyzer Test ===\n")
    
    # Test 1: Get current region info
    print("1. Testing current region info...")
    region_info = await get_current_region_info()
    print(f"Region Info: {region_info}\n")
    
    # Test 2: Analyze resources in current region
    print("2. Testing single region resource analysis...")
    try:
        single_region_result = await analyze_all_resources_in_region()
        result_data = json.loads(single_region_result)
        print(f"Found {result_data.get('Summary', {}).get('TotalResources', 0)} resources in current region")
        print(f"Service breakdown: {result_data.get('Summary', {}).get('ServiceBreakdown', {})}\n")
    except Exception as e:
        print(f"Error in single region analysis: {e}\n")
    
    # Test 3: Billing analysis
    print("3. Testing billing and usage analysis...")
    try:
        billing_result = await analyze_billing_and_usage()
        result_data = json.loads(billing_result)
        print(f"Total cost: {result_data.get('TotalCost', 'N/A')}")
        print(f"Top services by cost: {len(result_data.get('ServiceBreakdown', []))} services analyzed\n")
    except Exception as e:
        print(f"Error in billing analysis: {e}\n")
    
    # Test 4: Security analysis
    print("4. Testing security analysis...")
    try:
        security_result = await analyze_security_issues()
        result_data = json.loads(security_result)
        print(f"Security issues found: {result_data.get('Summary', {}).get('TotalIssues', 0)}")
        print(f"Critical issues: {result_data.get('Summary', {}).get('CriticalIssues', 0)}\n")
    except Exception as e:
        print(f"Error in security analysis: {e}\n")
    
    print("=== Test Complete ===")

if __name__ == "__main__":
    asyncio.run(test_resource_analysis())