"""
Log consolidator service that simulates Step 2 of the observability pipeline.
This module reads logs from local files (or CloudWatch in production), 
consolidates entries by UUID, and writes the consolidated results to a database file.

Acts like a cron job or triggered service that processes logs periodically.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from collections import defaultdict

# Production import (commented for demo)
# import boto3

class LogConsolidator:
    def __init__(self, use_cloudwatch: bool = False, region_name: str = 'ap-south-1'):
        """
        Initialize the log consolidator.
        
        Args:
            use_cloudwatch: If True, read from CloudWatch. If False, read from local files.
            region_name: AWS region for CloudWatch
        """
        self.use_cloudwatch = use_cloudwatch
        self.region_name = region_name
        
        # File paths for demo mode
        self.logs_input_file = 'logs/application.jsonl'
        self.metrics_input_file = 'logs/metrics.jsonl'
        self.consolidated_output_file = 'logs/consolidated_db.jsonl'
        self.processed_ids_file = 'logs/processed_correlation_ids.txt'
        
        # Ensure logs directory exists
        os.makedirs('logs', exist_ok=True)
        
        # Initialize CloudWatch clients (for production use)
        if use_cloudwatch:
            # Production code (requires boto3 import)
            # self.logs_client = boto3.client('logs', region_name=region_name)
            # self.cloudwatch_client = boto3.client('cloudwatch', region_name=region_name)
            self.logs_client = None  # Demo mode - no actual AWS client
            self.cloudwatch_client = None
        else:
            self.logs_client = None
            self.cloudwatch_client = None
    
    def read_logs_from_file(self, since_timestamp: Optional[str] = None) -> List[Dict]:
        """
        Read logs from local JSONL file (Demo mode).
        
        Args:
            since_timestamp: Only read logs after this timestamp (ISO format)
            
        Returns:
            List of log entries
        """
        logs = []
        
        if not os.path.exists(self.logs_input_file):
            print(f"📁 Log file not found: {self.logs_input_file}")
            return logs
        
        try:
            with open(self.logs_input_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            log_entry = json.loads(line)
                            
                            # Filter by timestamp if provided
                            if since_timestamp:
                                log_timestamp = log_entry.get('timestamp', '')
                                if log_timestamp < since_timestamp:
                                    continue
                            
                            logs.append(log_entry)
                        except json.JSONDecodeError as e:
                            print(f"⚠️ Skipping invalid JSON line: {e}")
            
            print(f"📖 Read {len(logs)} log entries from file")
            return logs
            
        except Exception as e:
            print(f"❌ Error reading logs from file: {str(e)}")
            return []
    
    def read_metrics_from_file(self, since_timestamp: Optional[str] = None) -> List[Dict]:
        """
        Read metrics from local JSONL file (Demo mode).
        
        Args:
            since_timestamp: Only read metrics after this timestamp (ISO format)
            
        Returns:
            List of metric entries
        """
        metrics = []
        
        if not os.path.exists(self.metrics_input_file):
            print(f"📁 Metrics file not found: {self.metrics_input_file}")
            return metrics
        
        try:
            with open(self.metrics_input_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            metric_entry = json.loads(line)
                            
                            # Filter by timestamp if provided
                            if since_timestamp:
                                metric_timestamp = metric_entry.get('timestamp', '')
                                if metric_timestamp < since_timestamp:
                                    continue
                            
                            metrics.append(metric_entry)
                        except json.JSONDecodeError as e:
                            print(f"⚠️ Skipping invalid JSON line: {e}")
            
            print(f"📊 Read {len(metrics)} metric entries from file")
            return metrics
            
        except Exception as e:
            print(f"❌ Error reading metrics from file: {str(e)}")
            return []
    
    def read_from_cloudwatch_logs(self, log_group: str, hours_back: int = 1) -> List[Dict]:
        """
        Read logs from AWS CloudWatch Logs (Production mode).
        
        Args:
            log_group: CloudWatch log group name
            hours_back: How many hours back to search
            
        Returns:
            List of log entries
        """
        try:
            # Calculate time range
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(hours=hours_back)
            
            start_timestamp = int(start_time.timestamp() * 1000)
            end_timestamp = int(end_time.timestamp() * 1000)
            
            logs = []
            
            # Get log events from CloudWatch
            paginator = self.logs_client.get_paginator('filter_log_events')
            
            for page in paginator.paginate(
                logGroupName=log_group,
                startTime=start_timestamp,
                endTime=end_timestamp
            ):
                for event in page['events']:
                    try:
                        # Parse the log message (assuming it's JSON)
                        log_entry = json.loads(event['message'])
                        log_entry['cloudwatch_timestamp'] = event['timestamp']
                        logs.append(log_entry)
                    except json.JSONDecodeError:
                        # Skip non-JSON log entries
                        continue
            
            print(f"☁️ Read {len(logs)} log entries from CloudWatch")
            return logs
            
        except Exception as e:
            print(f"❌ Error reading from CloudWatch Logs: {str(e)}")
            return []
    
    def consolidate_by_correlation_id(self, logs: List[Dict], metrics: List[Dict]) -> Dict[str, Dict]:
        """
        Consolidate logs and metrics by correlation ID.
        
        Args:
            logs: List of log entries
            metrics: List of metric entries
            
        Returns:
            Dictionary mapping correlation_id to consolidated data
        """
        consolidated = defaultdict(lambda: {
            'correlation_id': '',
            'first_timestamp': None,
            'last_timestamp': None,
            'logs': [],
            'metrics': [],
            'log_levels': defaultdict(int),
            'metric_summary': defaultdict(list),
            'total_events': 0,
            'duration_ms': 0,
            'status': 'unknown'
        })
        
        # Process logs
        for log_entry in logs:
            correlation_id = log_entry.get('correlation_id')
            if not correlation_id:
                continue  # Skip logs without correlation ID
            
            entry = consolidated[correlation_id]
            entry['correlation_id'] = correlation_id
            entry['logs'].append(log_entry)
            entry['total_events'] += 1
            
            # Track log levels
            level = log_entry.get('level', 'UNKNOWN')
            entry['log_levels'][level] += 1
            
            # Track timestamps
            timestamp = log_entry.get('timestamp')
            if timestamp:
                if not entry['first_timestamp'] or timestamp < entry['first_timestamp']:
                    entry['first_timestamp'] = timestamp
                if not entry['last_timestamp'] or timestamp > entry['last_timestamp']:
                    entry['last_timestamp'] = timestamp
            
            # Determine overall status from logs
            if level == 'ERROR':
                entry['status'] = 'error'
            elif level == 'WARNING' and entry['status'] == 'unknown':
                entry['status'] = 'warning'
            elif level == 'INFO' and entry['status'] == 'unknown':
                entry['status'] = 'success'
        
        # Process metrics
        for metric_entry in metrics:
            correlation_id = metric_entry.get('correlation_id')
            if not correlation_id:
                continue  # Skip metrics without correlation ID
            
            entry = consolidated[correlation_id]
            entry['metrics'].append(metric_entry)
            entry['total_events'] += 1
            
            # Summarize metrics
            metric_name = metric_entry.get('metric_name', 'unknown')
            metric_value = metric_entry.get('value', 0)
            entry['metric_summary'][metric_name].append(metric_value)
        
        # Calculate duration and final metrics
        for correlation_id, entry in consolidated.items():
            # Calculate duration
            if entry['first_timestamp'] and entry['last_timestamp']:
                try:
                    first_dt = datetime.fromisoformat(entry['first_timestamp'].replace('Z', '+00:00'))
                    last_dt = datetime.fromisoformat(entry['last_timestamp'].replace('Z', '+00:00'))
                    entry['duration_ms'] = int((last_dt - first_dt).total_seconds() * 1000)
                except ValueError:
                    entry['duration_ms'] = 0
            
            # Aggregate metrics (sum, average, etc.)
            aggregated_metrics = {}
            for metric_name, values in entry['metric_summary'].items():
                aggregated_metrics[metric_name] = {
                    'count': len(values),
                    'sum': sum(values),
                    'avg': sum(values) / len(values) if values else 0,
                    'min': min(values) if values else 0,
                    'max': max(values) if values else 0
                }
            entry['aggregated_metrics'] = aggregated_metrics
        
        print(f"🔗 Consolidated {len(consolidated)} correlation IDs")
        return dict(consolidated)
    
    def get_processed_correlation_ids(self) -> set:
        """
        Get the set of already processed correlation IDs.
        
        Returns:
            Set of correlation IDs that have been processed
        """
        processed_ids = set()
        
        if os.path.exists(self.processed_ids_file):
            try:
                with open(self.processed_ids_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        correlation_id = line.strip()
                        if correlation_id:
                            processed_ids.add(correlation_id)
            except Exception as e:
                print(f"⚠️ Error reading processed IDs: {str(e)}")
        
        return processed_ids
    
    def mark_as_processed(self, correlation_ids: List[str]):
        """
        Mark correlation IDs as processed.
        
        Args:
            correlation_ids: List of correlation IDs to mark as processed
        """
        try:
            with open(self.processed_ids_file, 'a', encoding='utf-8') as f:
                for correlation_id in correlation_ids:
                    f.write(f"{correlation_id}\n")
            print(f"✅ Marked {len(correlation_ids)} correlation IDs as processed")
        except Exception as e:
            print(f"❌ Error marking as processed: {str(e)}")
    
    def write_to_database_file(self, consolidated_data: Dict[str, Dict]):
        """
        Write consolidated data to database file (simulating DB write).
        
        Args:
            consolidated_data: Dictionary of consolidated data by correlation ID
        """
        if not consolidated_data:
            print("📝 No data to write to database")
            return
        
        try:
            with open(self.consolidated_output_file, 'a', encoding='utf-8') as f:
                for correlation_id, data in consolidated_data.items():
                    # Create database record
                    db_record = {
                        'correlation_id': correlation_id,
                        'processed_timestamp': datetime.utcnow().isoformat(),
                        'first_event_timestamp': data['first_timestamp'],
                        'last_event_timestamp': data['last_timestamp'],
                        'duration_ms': data['duration_ms'],
                        'total_events': data['total_events'],
                        'log_count': len(data['logs']),
                        'metric_count': len(data['metrics']),
                        'log_levels': dict(data['log_levels']),
                        'status': data['status'],
                        'aggregated_metrics': data.get('aggregated_metrics', {}),
                        'summary': {
                            'info_logs': data['log_levels'].get('INFO', 0),
                            'warning_logs': data['log_levels'].get('WARNING', 0),
                            'error_logs': data['log_levels'].get('ERROR', 0),
                            'total_latency_ms': data.get('aggregated_metrics', {}).get('TotalLatencyMs', {}).get('sum', 0),
                            'success_count': data.get('aggregated_metrics', {}).get('SuccessCount', {}).get('sum', 0),
                            'error_count': data.get('aggregated_metrics', {}).get('ErrorCount', {}).get('sum', 0),
                        }
                    }
                    
                    # Write as JSONL
                    f.write(json.dumps(db_record) + '\n')
            
            print(f"💾 Written {len(consolidated_data)} consolidated records to database file")
            print(f"📁 Database file: {self.consolidated_output_file}")
            
        except Exception as e:
            print(f"❌ Error writing to database file: {str(e)}")
            raise
    
    def process_logs(self, hours_back: int = 1):
        """
        Main processing function - reads logs, consolidates, and writes to DB.
        This simulates a cron job or triggered service.
        
        Args:
            hours_back: How many hours back to process logs
        """
        print("🔄 Starting log consolidation process...")
        print(f"⏱️ Processing logs from the last {hours_back} hour(s)")
        
        # Calculate timestamp threshold
        threshold_time = datetime.utcnow() - timedelta(hours=hours_back)
        since_timestamp = threshold_time.isoformat()
        
        # Get already processed correlation IDs
        processed_ids = self.get_processed_correlation_ids()
        print(f"📋 Found {len(processed_ids)} already processed correlation IDs")
        
        if self.use_cloudwatch:
            # Production: Read from CloudWatch
            logs = self.read_from_cloudwatch_logs('/app/logs', hours_back)
            # Note: In production, you'd also read metrics from CloudWatch Metrics API
            metrics = []  # Placeholder for CloudWatch metrics
        else:
            # Demo: Read from local files
            logs = self.read_logs_from_file(since_timestamp)
            metrics = self.read_metrics_from_file(since_timestamp)
        
        # Filter out already processed logs and metrics
        new_logs = [log for log in logs if log.get('correlation_id') not in processed_ids]
        new_metrics = [metric for metric in metrics if metric.get('correlation_id') not in processed_ids]
        
        print(f"📊 Found {len(new_logs)} new log entries and {len(new_metrics)} new metric entries")
        
        if not new_logs and not new_metrics:
            print("✅ No new data to process")
            return
        
        # Consolidate by correlation ID
        consolidated_data = self.consolidate_by_correlation_id(new_logs, new_metrics)
        
        if not consolidated_data:
            print("✅ No data to consolidate")
            return
        
        # Write consolidated data to database file
        self.write_to_database_file(consolidated_data)
        
        # Mark correlation IDs as processed
        new_correlation_ids = list(consolidated_data.keys())
        self.mark_as_processed(new_correlation_ids)
        
        print(f"✅ Successfully processed {len(new_correlation_ids)} correlation IDs")
        
        # Print summary
        self.print_consolidation_summary(consolidated_data)
    
    def print_consolidation_summary(self, consolidated_data: Dict[str, Dict]):
        """
        Print a summary of the consolidation results.
        
        Args:
            consolidated_data: Dictionary of consolidated data
        """
        print("\n📈 CONSOLIDATION SUMMARY")
        print("=" * 50)
        
        for correlation_id, data in consolidated_data.items():
            print(f"\n🔗 Correlation ID: {correlation_id[:32]}...")
            print(f"   ⏱️  Duration: {data['duration_ms']}ms")
            print(f"   📊 Events: {len(data['logs'])} logs, {len(data['metrics'])} metrics")
            print(f"   📈 Status: {data['status'].upper()}")
            
            # Log level breakdown
            if data['log_levels']:
                levels = [f"{level}:{count}" for level, count in data['log_levels'].items()]
                print(f"   📝 Log levels: {', '.join(levels)}")
            
            # Key metrics
            if data.get('aggregated_metrics'):
                key_metrics = []
                metrics = data['aggregated_metrics']
                if 'TotalLatencyMs' in metrics:
                    key_metrics.append(f"Latency:{metrics['TotalLatencyMs']['sum']}ms")
                if 'ErrorCount' in metrics:
                    key_metrics.append(f"Errors:{metrics['ErrorCount']['sum']}")
                if key_metrics:
                    print(f"   🎯 Key metrics: {', '.join(key_metrics)}")

def main():
    """
    Main function to demonstrate the log consolidator.
    """
    print("🎯 Starting Log Consolidator - Step 2: Log Consolidation")
    print("This reads logs from files and consolidates them by UUID")
    
    # Initialize consolidator (using local files, not CloudWatch)
    consolidator = LogConsolidator(use_cloudwatch=False)
    
    # Process logs (simulating a cron job run)
    consolidator.process_logs(hours_back=24)  # Process last 24 hours
    
    print("\n✅ Consolidation completed! Check the following files:")
    print(f"💾 Consolidated DB: {consolidator.consolidated_output_file}")
    print(f"📋 Processed IDs: {consolidator.processed_ids_file}")

if __name__ == '__main__':
    main()

"""
Production CloudWatch Integration (Commented for Reference):

# To use with actual AWS CloudWatch:
consolidator = LogConsolidator(use_cloudwatch=True, region_name='ap-south-1')

# Required IAM permissions:
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "logs:FilterLogEvents",
                "logs:DescribeLogGroups",
                "logs:DescribeLogStreams",
                "cloudwatch:GetMetricStatistics",
                "cloudwatch:ListMetrics"
            ],
            "Resource": "*"
        }
    ]
}

# For production deployment as Lambda function:
# 1. Package this code in a Lambda deployment package
# 2. Set trigger: CloudWatch Events (cron schedule)
# 3. Configure environment variables for log groups, time ranges
# 4. Use RDS or DynamoDB instead of local file for database writes

# For production deployment as ECS task:
# 1. Create ECS task definition with this code
# 2. Schedule with ECS Scheduled Tasks (cron-like)
# 3. Use environment variables for configuration
# 4. Connect to actual database (RDS, DynamoDB, etc.)

# Example cron schedule (every 5 minutes):
# cron(0/5 * * * ? *)
"""