# logs_publisher.py
"""
Module for publishing structured logs to CloudWatch Logs (production) or local file (demo).
Supports UUID-based correlation for tracking related log entries.
"""

import time
import json
import os
from datetime import datetime
from typing import Optional, Dict, List

# Production import (commented for demo)
# import boto3

class LogsPublisher:
    def __init__(self, use_cloudwatch: bool = False, region_name: str = 'ap-south-1', 
                 log_group: str = '/app/logs', log_stream: str = 'container-1'):
        """
        Initialize the logs publisher.
        
        Args:
            use_cloudwatch: If True, use actual CloudWatch Logs. If False, use local file.
            region_name: AWS region for CloudWatch
            log_group: CloudWatch log group name
            log_stream: CloudWatch log stream name
        """
        self.use_cloudwatch = use_cloudwatch
        self.region_name = region_name
        self.log_group = log_group
        self.log_stream = log_stream
        self.local_logs_file = 'logs/application.jsonl'
        
        # Ensure logs directory exists for demo mode
        if not use_cloudwatch:
            os.makedirs('logs', exist_ok=True)
        
        # Initialize CloudWatch Logs client (for production use)
        if use_cloudwatch:
            # Production code (requires boto3 import)
            # self.client = boto3.client('logs', region_name=region_name)
            # self.setup_cloudwatch_logs()
            self.client = None  # Demo mode - no actual AWS client
        else:
            self.client = None
    
    def setup_cloudwatch_logs(self):
        """
        Setup CloudWatch log group and stream (Production only).
        """
        try:
            # Create log group if it doesn't exist
            self.client.create_log_group(logGroupName=self.log_group)
            print(f"✅ Created log group: {self.log_group}")
        except self.client.exceptions.ResourceAlreadyExistsException:
            print(f"📋 Log group already exists: {self.log_group}")
        except Exception as e:
            print(f"❌ Error creating log group: {str(e)}")

        try:
            # Create log stream if it doesn't exist
            self.client.create_log_stream(
                logGroupName=self.log_group, 
                logStreamName=self.log_stream
            )
            print(f"✅ Created log stream: {self.log_stream}")
        except self.client.exceptions.ResourceAlreadyExistsException:
            print(f"📋 Log stream already exists: {self.log_stream}")
        except Exception as e:
            print(f"❌ Error creating log stream: {str(e)}")
    
    def send_log(self, level: str, message: str, correlation_id: Optional[str] = None, 
                 extra_data: Optional[Dict] = None):
        """
        Send a log entry to CloudWatch Logs or local file.
        
        Args:
            level: Log level (INFO, ERROR, WARNING, DEBUG)
            message: Log message
            correlation_id: UUID for correlating related log entries
            extra_data: Additional structured data to include in log
        """
        timestamp = time.time()
        
        if extra_data is None:
            extra_data = {}
        
        log_entry = {
            'timestamp': datetime.fromtimestamp(timestamp).isoformat(),
            'level': level,
            'message': message,
            'correlation_id': correlation_id,
            **extra_data
        }
        
        if self.use_cloudwatch:
            self._send_to_cloudwatch(log_entry, timestamp)
        else:
            self._send_to_file(log_entry)
    
    def _send_to_cloudwatch(self, log_entry: Dict, timestamp: float):
        """
        Send log entry to AWS CloudWatch Logs (Production).
        """
        try:
            # Convert timestamp to milliseconds for CloudWatch
            timestamp_ms = int(timestamp * 1000)
            
            event = [{
                'timestamp': timestamp_ms, 
                'message': json.dumps(log_entry)
            }]
            
            response = self.client.put_log_events(
                logGroupName=self.log_group,
                logStreamName=self.log_stream,
                logEvents=event
            )
            
            print(f"✅ Log sent to CloudWatch: {log_entry['level']} - {log_entry['message'][:50]}...")
            return response
            
        except Exception as e:
            print(f"❌ Error sending log to CloudWatch: {str(e)}")
            raise
    
    def _send_to_file(self, log_entry: Dict):
        """
        Send log entry to local file (Demo).
        """
        try:
            # Append to JSONL file (one JSON object per line)
            with open(self.local_logs_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')
            
            print(f"📝 Log written to file: {log_entry['level']} - {log_entry['message'][:50]}...")
            
        except Exception as e:
            print(f"❌ Error writing log to file: {str(e)}")
            raise
    
    def send_multiple_logs(self, log_entries: List[Dict], correlation_id: str):
        """
        Send multiple related log entries with the same correlation ID.
        
        Args:
            log_entries: List of log entry dictionaries
            correlation_id: UUID for correlating all entries
        """
        print(f"\n📤 Sending {len(log_entries)} related log entries for correlation ID: {correlation_id}")
        
        for entry in log_entries:
            self.send_log(
                level=entry.get('level', 'INFO'),
                message=entry.get('message', ''),
                correlation_id=correlation_id,
                extra_data=entry.get('extra_data', {})
            )

# Example usage patterns
def example_usage():
    """
    Demonstrate different ways to use the LogsPublisher.
    """
    print("=== LogsPublisher Demo ===")
    
    # Initialize for demo mode (local file)
    logger = LogsPublisher(use_cloudwatch=False)
    
    # Example correlation ID (UUID)
    correlation_id = "req-12345-abcde"
    
    # Send individual logs with same correlation ID
    print(f"\n📋 Sending individual logs for correlation ID: {correlation_id}")
    
    logger.send_log('INFO', 'Request received', correlation_id, 
                   {'endpoint': '/api/process', 'method': 'POST'})
    
    logger.send_log('INFO', 'Validating input data', correlation_id,
                   {'validation_time_ms': 15})
    
    logger.send_log('INFO', 'Processing message', correlation_id,
                   {'processing_time_ms': 250, 'queue_size': 5})
    
    logger.send_log('INFO', 'Writing to database', correlation_id,
                   {'db_write_time_ms': 45, 'records_written': 1})
    
    logger.send_log('INFO', 'Request completed successfully', correlation_id,
                   {'total_time_ms': 310, 'status': 'success'})
    
    # Example of sending multiple logs at once
    correlation_id_2 = "req-67890-fghij"
    
    batch_logs = [
        {
            'level': 'INFO',
            'message': 'Batch job started',
            'extra_data': {'job_id': 'batch-001', 'items_to_process': 100}
        },
        {
            'level': 'WARNING',
            'message': 'Slow processing detected',
            'extra_data': {'processing_time_ms': 5000, 'threshold_ms': 3000}
        },
        {
            'level': 'ERROR',
            'message': 'Failed to process item',
            'extra_data': {'item_id': 'item-042', 'error_code': 'TIMEOUT'}
        },
        {
            'level': 'INFO',
            'message': 'Retrying failed item',
            'extra_data': {'item_id': 'item-042', 'retry_attempt': 1}
        },
        {
            'level': 'INFO',
            'message': 'Batch job completed',
            'extra_data': {'processed': 99, 'failed': 1, 'total_time_ms': 25000}
        }
    ]
    
    logger.send_multiple_logs(batch_logs, correlation_id_2)
    
    print(f"\n📁 All logs written to: {logger.local_logs_file}")

if __name__ == '__main__':
    example_usage()

"""
Production CloudWatch Logs Code (Commented for Reference):

# To use with actual AWS CloudWatch Logs:
logger = LogsPublisher(use_cloudwatch=True, region_name='ap-south-1', 
                      log_group='/app/logs', log_stream='container-1')

# Required IAM permissions for CloudWatch Logs:
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents",
                "logs:DescribeLogGroups",
                "logs:DescribeLogStreams"
            ],
            "Resource": "arn:aws:logs:ap-south-1:*:*"
        }
    ]
}

# Environment variables for AWS:
# AWS_ACCESS_KEY_ID=your_access_key
# AWS_SECRET_ACCESS_KEY=your_secret_key
# AWS_DEFAULT_REGION=ap-south-1

# To view logs in AWS Console:
# CloudWatch → Logs → Log Groups → /app/logs → container-1

# To search logs by correlation ID:
# Use filter pattern: [timestamp, level, correlation_id="req-12345-abcde"]
"""