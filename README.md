# AWS CloudWatch Observability Demo

This project demonstrates a streamlined observability pipeline that simulates AWS CloudWatch logging and metrics collection using local files for demo purposes, while keeping the actual AWS code commented and ready for production use.

## 🎯 Project Overview

The demo implements a **streamlined 2-step observability pipeline**:

### Step 1: Log and Metrics Generation
- **Multiple logs per UUID**: Each request generates 4 different log entries with the same correlation ID
- **Comprehensive metrics**: Each request produces 7+ metrics with correlation ID tracking
- **Realistic simulation**: Simulates request processing, validation, and database writes

### Step 2: Log Consolidation  
- **UUID-based consolidation**: Reads logs and metrics from files and groups by correlation ID
- **Data aggregation**: Calculates summaries, durations, error counts, and metric statistics
- **Database simulation**: Writes consolidated records to a file (simulating DB storage)

## 📁 Project Structure

```
├── main_demo.py           # Main orchestration script
├── demo_app.py            # Step 1: Application that generates logs/metrics
├── logs_publisher.py      # Module for publishing structured logs
├── metrics_publisher.py   # Module for publishing metrics
├── log_consolidator.py    # Step 2: Consolidates logs by correlation ID
└── logs/                  # Generated demo files
    ├── application.jsonl      # Raw application logs
    ├── metrics.jsonl          # Raw metrics data
    ├── consolidated_db.jsonl  # Consolidated database records
    └── processed_correlation_ids.txt  # Tracking processed IDs
```

## 🚀 Quick Start

### Run Complete Demo
```bash
python main_demo.py
```

### Run Individual Steps
```bash
# Step 1 only: Generate logs and metrics
python main_demo.py step1

# Step 2 only: Consolidate existing logs
python main_demo.py step2

# Clean up demo files
python main_demo.py clean
```

### Run Individual Modules
```bash
# Test metrics publisher
python metrics_publisher.py

# Test logs publisher  
python logs_publisher.py

# Test demo application
python demo_app.py

# Test log consolidator
python log_consolidator.py
```

## 📊 What Each Step Does

### Step 1: Log Generation (`demo_app.py`)
For each request with a unique correlation ID, generates:

1. **Request Received**: Initial request log with endpoint info
2. **Input Validation**: Validation completion with timing metrics
3. **Database Write**: DB operation logs with latency metrics  
4. **Request Completion**: Final status (success/error) with total timing

**Generated Files:**
- `logs/application.jsonl` - Structured logs (JSON Lines format)
- `logs/metrics.jsonl` - Metrics data (JSON Lines format)

### Step 2: Log Consolidation (`log_consolidator.py`)
Simulates a cron job that:

1. **Reads** logs and metrics from files (or CloudWatch in production)
2. **Groups** all entries by correlation ID
3. **Aggregates** metrics (sum, avg, min, max) and log level counts
4. **Calculates** request duration, status, and summary statistics
5. **Writes** consolidated records to database file
6. **Tracks** processed correlation IDs to avoid duplicates

**Generated Files:**
- `logs/consolidated_db.jsonl` - Consolidated database records
- `logs/processed_correlation_ids.txt` - Processed correlation ID tracking

## 📈 Sample Data Flow

### Input (Step 1)
```json
// Application Log Entry
{
  "timestamp": "2025-10-29T23:44:28.010109",
  "level": "INFO", 
  "message": "Request received",
  "correlation_id": "385a6d73-0be8-4133-a21e-a68fd68a6359",
  "endpoint": "/api/process"
}

// Metrics Entry
{
  "timestamp": "2025-10-29T23:44:28.015338",
  "metric_name": "ProcessingLatencyMs", 
  "value": 139,
  "unit": "Milliseconds",
  "correlation_id": "385a6d73-0be8-4133-a21e-a68fd68a6359"
}
```

### Output (Step 2)
```json
// Consolidated Database Record
{
  "correlation_id": "385a6d73-0be8-4133-a21e-a68fd68a6359",
  "processed_timestamp": "2025-10-29T18:14:33.144036",
  "duration_ms": 229,
  "total_events": 11,
  "log_count": 4,
  "metric_count": 7,
  "status": "success",
  "aggregated_metrics": {
    "ProcessingLatencyMs": {"sum": 139, "avg": 139.0},
    "TotalLatencyMs": {"sum": 229, "avg": 229.0}
  },
  "summary": {
    "info_logs": 4,
    "error_logs": 0,
    "total_latency_ms": 229
  }
}
```

## 🔧 Production Configuration

### For AWS CloudWatch Integration

1. **Enable CloudWatch mode**:
   ```python
   # In each module, change:
   use_cloudwatch=True
   ```

2. **Install dependencies**:
   ```bash
   pip install boto3
   ```

3. **Uncomment AWS imports**:
   ```python
   import boto3  # Uncomment this line
   ```

4. **Set environment variables**:
   ```bash
   export AWS_ACCESS_KEY_ID=your_access_key
   export AWS_SECRET_ACCESS_KEY=your_secret_key  
   export AWS_DEFAULT_REGION=ap-south-1
   ```

5. **Required IAM permissions**:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "cloudwatch:PutMetricData",
           "logs:CreateLogGroup",
           "logs:CreateLogStream", 
           "logs:PutLogEvents",
           "logs:FilterLogEvents"
         ],
         "Resource": "*"
       }
     ]
   }
   ```

### Deployment Options

#### AWS Lambda (Serverless)
- **Step 1**: Deploy as API Gateway + Lambda function
- **Step 2**: Deploy as scheduled Lambda (CloudWatch Events cron)

#### ECS (Containerized)  
- **Step 1**: Deploy as ECS service with load balancer
- **Step 2**: Deploy as ECS scheduled task

#### Kubernetes
- **Step 1**: Deploy as Deployment + Service
- **Step 2**: Deploy as CronJob

## 🏗️ Architecture Benefits

### Demo Mode (Current)
- ✅ **No AWS dependencies** - runs locally
- ✅ **File-based storage** - easy to inspect and debug
- ✅ **Streamlined workflow** - direct Container → CloudWatch → Database flow
- ✅ **Simplified pipeline** - no message queue complexity
- ✅ **Realistic data** - generates authentic log patterns

### Production Mode (AWS)
- ✅ **Scalable** - CloudWatch handles any volume
- ✅ **Durable** - AWS manages data persistence  
- ✅ **Integrated** - Works with other AWS services
- ✅ **Observable** - Built-in dashboards and alerting

## 🎮 Demo Features Demonstrated

### Observability Patterns
- **Correlation ID tracking** across multiple log entries
- **Structured logging** with consistent JSON format  
- **Metric aggregation** with statistical summaries
- **Error tracking** and status categorization
- **Duration calculation** from first to last event
- **Batch processing** with duplicate detection

### Real-world Scenarios
- **Successful requests** with normal processing times
- **Failed requests** with error logging and metrics
- **Variable latencies** simulating real application behavior
- **Multiple endpoints** and processing patterns
- **Database operation tracking** and write performance metrics

## 🔍 Viewing Results

After running the demo, you can examine the generated files:

```bash
# View raw logs
type logs\application.jsonl

# View raw metrics  
type logs\metrics.jsonl

# View consolidated results (pretty-printed)
type logs\consolidated_db.jsonl | Select-Object -First 1 | python -m json.tool

# Check processed correlation IDs
type logs\processed_correlation_ids.txt
```

## 🚀 Next Steps

1. **Add more metrics** - CPU usage, memory, custom business metrics
2. **Implement alerting** - Add thresholds and notification logic  
3. **Add dashboards** - Create visualization for the consolidated data
4. **Scale testing** - Generate thousands of requests to test performance
5. **Add database integration** - Replace file storage with actual database
6. **Implement real cron** - Use actual cron jobs or scheduled tasks
7. **Add message queues** - Optional SQS integration for decoupled processing

---

This demo provides a streamlined, working example of AWS CloudWatch-style observability with a direct Container → CloudWatch → Database flow that you can run locally and easily transition to production AWS services! 🎯