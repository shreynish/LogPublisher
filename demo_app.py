# demo_app.py
"""
Demo application that simulates a real-world service generating multiple logs and metrics
for a single request UUID. This demonstrates Step 1 of the observability pipeline.
"""

import uuid
import random
import time
from metrics_publisher import MetricsPublisher
from logs_publisher import LogsPublisher

class DemoApplication:
    def __init__(self, use_cloudwatch: bool = False):
        """
        Initialize the demo application with observability components.
        
        Args:
            use_cloudwatch: If True, use actual AWS services. If False, use local files.
        """
        self.use_cloudwatch = use_cloudwatch
        self.metrics_publisher = MetricsPublisher(use_cloudwatch=use_cloudwatch)
        self.logs_publisher = LogsPublisher(use_cloudwatch=use_cloudwatch)
        
        print(f"🚀 Demo Application initialized (CloudWatch: {'ON' if use_cloudwatch else 'OFF'})")
    
    def process_log_pipeline_request(self, correlation_id: str = None):
        """
        Simulate processing a log pipeline request with comprehensive observability.
        This generates 4 different log entries and corresponding metrics for a single UUID.
        
        Args:
            correlation_id: Optional UUID for correlation. If None, generates a new one.
        """
        if correlation_id is None:
            correlation_id = str(uuid.uuid4())
        
        print(f"\n🔄 Processing log pipeline request: {correlation_id}")
        print("=" * 60)
        
        # Step 1: Request received
        start_time = time.time()
        self._log_and_metric_request_received(correlation_id)
        
        # Step 2: Input validation
        validation_time = random.randint(10, 50)
        time.sleep(validation_time / 1000)  # Simulate processing time
        self._log_and_metric_validation(correlation_id, validation_time)
        
        # Step 3: Database write operation
        db_write_time = random.randint(20, 100)
        time.sleep(db_write_time / 1000)
        records_written = random.randint(1, 5)
        self._log_and_metric_database_write(correlation_id, db_write_time, records_written)
        
        # Step 4: Request completion
        total_time = int((time.time() - start_time) * 1000)
        success = random.choice([True, True, True, False])  # 75% success rate
        self._log_and_metric_completion(correlation_id, total_time, success)
        
        print(f"✅ Request {correlation_id} processed in {total_time}ms")
        return correlation_id
    
    def _log_and_metric_request_received(self, correlation_id: str):
        """Log and metric for request received."""
        endpoint = random.choice(['/api/process', '/api/batch', '/api/stream'])
        method = 'POST'
        
        # Log the event
        self.logs_publisher.send_log(
            level='INFO',
            message='Request received',
            correlation_id=correlation_id,
            extra_data={
                'endpoint': endpoint,
                'method': method,
                'user_agent': 'LogProcessor/1.0',
                'source_ip': '192.168.1.100'
            }
        )
        
        # Publish metric
        self.metrics_publisher.publish_metric(
            metric_name='RequestsReceived',
            value=1,
            unit='Count',
            dimensions={'Endpoint': endpoint, 'Method': method},
            correlation_id=correlation_id
        )
    
    def _log_and_metric_validation(self, correlation_id: str, validation_time: int):
        """Log and metric for input validation."""
        fields_validated = random.randint(3, 10)
        
        # Log the event
        self.logs_publisher.send_log(
            level='INFO',
            message='Input validation completed',
            correlation_id=correlation_id,
            extra_data={
                'validation_time_ms': validation_time,
                'fields_validated': fields_validated,
                'validation_status': 'passed'
            }
        )
        
        # Publish metrics
        self.metrics_publisher.publish_metric(
            metric_name='ValidationLatencyMs',
            value=validation_time,
            unit='Milliseconds',
            correlation_id=correlation_id
        )
        
        self.metrics_publisher.publish_metric(
            metric_name='FieldsValidated',
            value=fields_validated,
            unit='Count',
            correlation_id=correlation_id
        )
    

    def _log_and_metric_database_write(self, correlation_id: str, db_write_time: int, records_written: int):
        """Log and metric for database write operation."""
        table_name = random.choice(['logs', 'metrics', 'events'])
        
        # Log the event
        self.logs_publisher.send_log(
            level='INFO',
            message='Database write completed',
            correlation_id=correlation_id,
            extra_data={
                'db_write_time_ms': db_write_time,
                'records_written': records_written,
                'table_name': table_name,
                'db_connection_pool': 'primary'
            }
        )
        
        # Publish metrics
        self.metrics_publisher.publish_metric(
            metric_name='DBWriteLatencyMs',
            value=db_write_time,
            unit='Milliseconds',
            dimensions={'TableName': table_name},
            correlation_id=correlation_id
        )
        
        self.metrics_publisher.publish_metric(
            metric_name='RecordsWritten',
            value=records_written,
            unit='Count',
            dimensions={'TableName': table_name},
            correlation_id=correlation_id
        )
    
    def _log_and_metric_completion(self, correlation_id: str, total_time: int, success: bool):
        """Log and metric for request completion."""
        if success:
            # Success case
            self.logs_publisher.send_log(
                level='INFO',
                message='Request completed successfully',
                correlation_id=correlation_id,
                extra_data={
                    'total_time_ms': total_time,
                    'status': 'success',
                    'response_code': 200
                }
            )
            
            self.metrics_publisher.publish_metric(
                metric_name='SuccessCount',
                value=1,
                unit='Count',
                correlation_id=correlation_id
            )
        else:
            # Error case
            error_type = random.choice(['TIMEOUT', 'CONNECTION_ERROR', 'VALIDATION_FAILED'])
            
            self.logs_publisher.send_log(
                level='ERROR',
                message=f'Request failed: {error_type}',
                correlation_id=correlation_id,
                extra_data={
                    'total_time_ms': total_time,
                    'status': 'error',
                    'error_type': error_type,
                    'response_code': 500
                }
            )
            
            self.metrics_publisher.publish_metric(
                metric_name='ErrorCount',
                value=1,
                unit='Count',
                dimensions={'ErrorType': error_type},
                correlation_id=correlation_id
            )
        
        # Always publish total latency
        self.metrics_publisher.publish_metric(
            metric_name='TotalLatencyMs',
            value=total_time,
            unit='Milliseconds',
            correlation_id=correlation_id
        )
    
    def simulate_multiple_requests(self, num_requests: int = 3):
        """
        Simulate multiple concurrent requests to generate diverse logs and metrics.
        
        Args:
            num_requests: Number of requests to simulate
        """
        print(f"\n🚀 Simulating {num_requests} concurrent requests...")
        
        correlation_ids = []
        
        for i in range(num_requests):
            print(f"\n--- Request {i+1}/{num_requests} ---")
            correlation_id = self.process_log_pipeline_request()
            correlation_ids.append(correlation_id)
            
            # Small delay between requests
            time.sleep(0.1)
        
        print(f"\n📊 Generated logs and metrics for {len(correlation_ids)} requests:")
        for i, cid in enumerate(correlation_ids, 1):
            print(f"  {i}. {cid}")
        
        return correlation_ids

def main():
    """
    Main function to demonstrate the demo application.
    """
    print("🎯 Starting Demo Application - Step 1: Log Generation")
    print("This simulates generating multiple logs and metrics for single UUIDs")
    
    # Initialize demo app (using local files, not CloudWatch)
    app = DemoApplication(use_cloudwatch=False)
    
    # Simulate single request
    print("\n" + "="*60)
    print("SINGLE REQUEST DEMO")
    print("="*60)
    app.process_log_pipeline_request()
    
    # Simulate multiple requests
    print("\n" + "="*60)
    print("MULTIPLE REQUESTS DEMO")
    print("="*60)
    app.simulate_multiple_requests(num_requests=3)
    
    print("\n✅ Demo completed! Check the following files:")
    print(f"📝 Logs: {app.logs_publisher.local_logs_file}")
    print(f"📊 Metrics: {app.metrics_publisher.local_metrics_file}")
    print("\n💡 Next step: Run log_consolidator.py to process these logs")

if __name__ == '__main__':
    main()

"""
Real-world Usage Notes:

1. In production, set use_cloudwatch=True:
   app = DemoApplication(use_cloudwatch=True)

2. This would require proper AWS credentials and permissions.

3. The correlation_id in production would typically come from:
   - HTTP request headers (X-Correlation-ID)
   - Message queue attributes
   - Generated at API gateway level

4. Common patterns for correlation ID generation:
   - UUID4: str(uuid.uuid4())
   - Timestamp + random: f"{int(time.time())}-{random.randint(1000, 9999)}"
   - Request-based: f"req-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8]}"

5. For distributed systems, correlation ID should be passed through:
   - HTTP headers
   - Message queue metadata
   - Database transaction context
   - Lambda function context
"""