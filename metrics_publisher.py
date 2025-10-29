# metrics_publisher.py
"""
Module for publishing metrics to CloudWatch (production) or local file (demo).
Supports both direct metrics publishing and UUID-based correlation.
"""

import time
import json
import os
from datetime import datetime
from typing import Optional, Dict

# Production import (commented for demo)
# import boto3

class MetricsPublisher:
    def __init__(self, use_cloudwatch: bool = False, region_name: str = 'ap-south-1'):
        """
        Initialize the metrics publisher.
        
        Args:
            use_cloudwatch: If True, use actual CloudWatch. If False, use local file.
            region_name: AWS region for CloudWatch
        """
        self.use_cloudwatch = use_cloudwatch
        self.region_name = region_name
        self.local_metrics_file = 'logs/metrics.jsonl'
        
        # Ensure logs directory exists for demo mode
        if not use_cloudwatch:
            os.makedirs('logs', exist_ok=True)
        
        # Initialize CloudWatch client (for production use)
        if use_cloudwatch:
            # Production code (requires boto3 import)
            # self.cloudwatch = boto3.client('cloudwatch', region_name=region_name)
            self.cloudwatch = None  # Demo mode - no actual AWS client
        else:
            self.cloudwatch = None
    
    def publish_metric(self, metric_name: str, value: float, unit: str = 'Count', 
                      dimensions: Optional[Dict[str, str]] = None, 
                      correlation_id: Optional[str] = None):
        """
        Publish a metric to CloudWatch or local file.
        
        Args:
            metric_name: Name of the metric
            value: Metric value
            unit: Metric unit (Count, Milliseconds, etc.)
            dimensions: Additional dimensions for the metric
            correlation_id: UUID for correlating related metrics
        """
        timestamp = time.time()
        
        if dimensions is None:
            dimensions = {}
        
        # Add default service dimension
        default_dimensions = {'Service': 'LogProcessor'}
        default_dimensions.update(dimensions)
        
        if self.use_cloudwatch:
            self._publish_to_cloudwatch(metric_name, value, unit, default_dimensions, timestamp)
        else:
            self._publish_to_file(metric_name, value, unit, default_dimensions, timestamp, correlation_id)
    
    def _publish_to_cloudwatch(self, metric_name: str, value: float, unit: str, 
                              dimensions: Dict[str, str], timestamp: float):
        """
        Publish metric to AWS CloudWatch (Production).
        """
        try:
            # Convert dimensions to CloudWatch format
            cw_dimensions = [{'Name': k, 'Value': v} for k, v in dimensions.items()]
            
            response = self.cloudwatch.put_metric_data(
                Namespace='App/ContainerMetrics',
                MetricData=[
                    {
                        'MetricName': metric_name,
                        'Timestamp': timestamp,
                        'Value': value,
                        'Unit': unit,
                        'Dimensions': cw_dimensions
                    },
                ]
            )
            print(f"✅ Metric '{metric_name}' sent to CloudWatch successfully")
            return response
            
        except Exception as e:
            print(f"❌ Error sending metric to CloudWatch: {str(e)}")
            raise
    
    def _publish_to_file(self, metric_name: str, value: float, unit: str, 
                        dimensions: Dict[str, str], timestamp: float, 
                        correlation_id: Optional[str] = None):
        """
        Publish metric to local file (Demo).
        """
        try:
            metric_data = {
                'timestamp': datetime.fromtimestamp(timestamp).isoformat(),
                'metric_name': metric_name,
                'value': value,
                'unit': unit,
                'dimensions': dimensions,
                'correlation_id': correlation_id,
                'namespace': 'App/ContainerMetrics'
            }
            
            # Append to JSONL file (one JSON object per line)
            with open(self.local_metrics_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(metric_data) + '\n')
            
            print(f"📝 Metric '{metric_name}' logged to file: {value} {unit}")
            
        except Exception as e:
            print(f"❌ Error writing metric to file: {str(e)}")
            raise

# Example usage patterns for different scenarios
def example_usage():
    """
    Demonstrate different ways to use the MetricsPublisher.
    """
    print("=== MetricsPublisher Demo ===")
    
    # Initialize for demo mode (local file)
    publisher = MetricsPublisher(use_cloudwatch=False)
    
    # Example correlation ID (UUID)
    correlation_id = "req-12345-abcde"
    
    # Publish various metrics for the same correlation ID
    publisher.publish_metric('LogsSent', 1, correlation_id=correlation_id)
    publisher.publish_metric('ProcessingLatencyMs', 250, unit='Milliseconds', correlation_id=correlation_id)
    publisher.publish_metric('ErrorCount', 0, correlation_id=correlation_id)
    publisher.publish_metric('DBWriteLatency', 45, unit='Milliseconds', correlation_id=correlation_id)
    publisher.publish_metric('MemoryUsageMB', 128, unit='Megabytes', correlation_id=correlation_id)
    
    print(f"\n📊 All metrics logged with correlation ID: {correlation_id}")
    print(f"📁 Check file: {publisher.local_metrics_file}")

if __name__ == '__main__':
    example_usage()

"""
Production CloudWatch Code (Commented for Reference):

# To use with actual AWS CloudWatch:
publisher = MetricsPublisher(use_cloudwatch=True, region_name='ap-south-1')

# Required IAM permissions for CloudWatch:
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "cloudwatch:PutMetricData"
            ],
            "Resource": "*"
        }
    ]
}

# Environment variables for AWS:
# AWS_ACCESS_KEY_ID=your_access_key
# AWS_SECRET_ACCESS_KEY=your_secret_key
# AWS_DEFAULT_REGION=ap-south-1

# To view metrics in AWS Console:
# CloudWatch → Metrics → App/ContainerMetrics → Service → LogProcessor
"""