"""
Main demonstration script that showcases the complete observability pipeline:

Step 1: Generate logs and metrics with correlation IDs (demo_app.py)
Step 2: Consolidate logs by correlation ID and write to database (log_consolidator.py)

This script orchestrates both steps to demonstrate the complete workflow.
"""

import os
import time
from demo_app import DemoApplication
from log_consolidator import LogConsolidator

def cleanup_demo_files():
    """
    Clean up any existing demo files to start fresh.
    """
    files_to_clean = [
        'logs/application.jsonl',
        'logs/metrics.jsonl',
        'logs/consolidated_db.jsonl',
        'logs/processed_correlation_ids.txt'
    ]
    
    cleaned_count = 0
    for file_path in files_to_clean:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                cleaned_count += 1
            except OSError as e:
                print(f"⚠️ Could not remove {file_path}: {e}")
    
    if cleaned_count > 0:
        print(f"🧹 Cleaned up {cleaned_count} existing demo files")
    else:
        print("✨ Starting with clean slate - no existing files found")

def demonstrate_step1_log_generation():
    """
    Demonstrate Step 1: Generate logs and metrics with correlation IDs.
    """
    print("\n" + "="*70)
    print("🎯 STEP 1: LOG AND METRICS GENERATION")
    print("="*70)
    print("Simulating a real application generating logs and metrics...")
    
    # Initialize demo app (using local files, not CloudWatch)
    app = DemoApplication(use_cloudwatch=False)
    
    # Generate multiple requests with different patterns
    print("\n📋 Generating diverse request patterns:")
    
    # Pattern 1: Successful requests
    print("\n1️⃣ Generating successful requests...")
    for i in range(3):
        correlation_id = app.process_log_pipeline_request()
        print(f"   ✅ Generated request: {correlation_id[:32]}...")
        time.sleep(0.2)  # Small delay between requests
    
    # Pattern 2: Mixed success/failure requests
    print("\n2️⃣ Generating mixed success/failure requests...")
    for i in range(2):
        correlation_id = app.process_log_pipeline_request()
        print(f"   🔄 Generated request: {correlation_id[:32]}...")
        time.sleep(0.2)
    
    print("\n📊 Step 1 completed! Generated logs and metrics.")
    print(f"📝 Logs file: {app.logs_publisher.local_logs_file}")
    print(f"📈 Metrics file: {app.metrics_publisher.local_metrics_file}")
    
    return app

def demonstrate_step2_log_consolidation():
    """
    Demonstrate Step 2: Consolidate logs by correlation ID.
    """
    print("\n" + "="*70)
    print("🎯 STEP 2: LOG CONSOLIDATION")
    print("="*70)
    print("Reading logs from files and consolidating by correlation ID...")
    
    # Initialize consolidator (using local files, not CloudWatch)
    consolidator = LogConsolidator(use_cloudwatch=False)
    
    # Process all logs (24 hours back to catch everything we just generated)
    consolidator.process_logs(hours_back=24)
    
    print("\n📊 Step 2 completed! Consolidated logs written to database.")
    print(f"💾 Database file: {consolidator.consolidated_output_file}")
    print(f"📋 Processed IDs file: {consolidator.processed_ids_file}")
    
    return consolidator

def show_file_contents(file_path: str, max_lines: int = 10, title: str = ""):
    """
    Display the contents of a file with formatting.
    
    Args:
        file_path: Path to the file to display
        max_lines: Maximum number of lines to show
        title: Title to display above the file contents
    """
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        print(f"\n📁 {title} ({len(lines)} lines)")
        print("-" * 60)
        
        for i, line in enumerate(lines[:max_lines], 1):
            line = line.strip()
            if line:
                # Truncate very long lines for readability
                if len(line) > 120:
                    line = line[:117] + "..."
                print(f"{i:2d}: {line}")
        
        if len(lines) > max_lines:
            print(f"... ({len(lines) - max_lines} more lines)")
        
    except Exception as e:
        print(f"❌ Error reading file {file_path}: {e}")

def demonstrate_complete_workflow():
    """
    Demonstrate the complete observability workflow.
    """
    print("🚀 STARTING COMPLETE OBSERVABILITY DEMO")
    print("="*70)
    print("This demo shows a complete observability pipeline:")
    print("• Step 1: Container → CloudWatch (Generate logs and metrics with correlation IDs)")
    print("• Step 2: CloudWatch → Database (Consolidate logs by correlation ID for database storage)")
    print("• Uses AWS CloudWatch for production-ready observability")
    
    # Clean up previous demo files
    cleanup_demo_files()
    
    # Step 1: Generate logs and metrics
    app = demonstrate_step1_log_generation()
    
    # Small delay to simulate time passage
    print("\n⏳ Waiting 2 seconds before consolidation...")
    time.sleep(2)
    
    # Step 2: Consolidate logs
    consolidator = demonstrate_step2_log_consolidation()
    
    # Show results
    print("\n" + "="*70)
    print("📋 DEMO RESULTS SUMMARY")
    print("="*70)
    
    # Show sample content from each file
    show_file_contents(
        app.logs_publisher.local_logs_file, 
        max_lines=5, 
        title="Sample Application Logs"
    )
    
    show_file_contents(
        app.metrics_publisher.local_metrics_file, 
        max_lines=5, 
        title="Sample Metrics Data"
    )
    
    show_file_contents(
        consolidator.consolidated_output_file, 
        max_lines=3, 
        title="Sample Consolidated Database Records"
    )
    
    print("\n" + "="*70)
    print("✅ DEMO COMPLETED SUCCESSFULLY!")
    print("="*70)
    print("What happened:")
    print("1️⃣ Generated multiple requests with unique correlation IDs")
    print("2️⃣ Each request produced 4 log entries and 6+ metric entries")
    print("3️⃣ Consolidator grouped all entries by correlation ID")
    print("4️⃣ Created summary database records for each request")
    print("\nIn production, this:")
    print("• Uses AWS CloudWatch Logs and Metrics for observability")
    print("• Can run as scheduled Lambda functions or ECS tasks")  
    print("• Should write to RDS/DynamoDB for consolidated data storage")
    print("• Enables real-time dashboards and alerting")

def run_single_step_demos():
    """
    Run individual step demos for testing purposes.
    """
    import sys
    
    if len(sys.argv) > 1:
        step = sys.argv[1].lower()
        
        if step == "step1":
            print("🎯 Running Step 1 Only: Log Generation")
            cleanup_demo_files()
            demonstrate_step1_log_generation()
            
        elif step == "step2":
            print("🎯 Running Step 2 Only: Log Consolidation")
            demonstrate_step2_log_consolidation()
            
        elif step == "clean":
            print("🧹 Cleaning up demo files")
            cleanup_demo_files()
            
        else:
            print("❌ Unknown step. Use: step1, step2, or clean")
            return
    else:
        # Run complete demo
        demonstrate_complete_workflow()

if __name__ == '__main__':
    run_single_step_demos()

"""
Usage Examples:

1. Run complete demo:
   python main_demo.py

2. Run only step 1 (log generation):
   python main_demo.py step1

3. Run only step 2 (log consolidation):
   python main_demo.py step2

4. Clean up demo files:
   python main_demo.py clean

Production Deployment Notes:

1. For AWS Lambda deployment:
   - Step 1: Deploy demo_app.py as API Gateway + Lambda
   - Step 2: Deploy log_consolidator.py as scheduled Lambda (cron)
   
2. For ECS deployment:
   - Step 1: Deploy demo_app.py as ECS service with load balancer
   - Step 2: Deploy log_consolidator.py as ECS scheduled task
   
3. For Kubernetes deployment:
   - Step 1: Deploy demo_app.py as Deployment + Service
   - Step 2: Deploy log_consolidator.py as CronJob

4. Environment variables for production:
   - USE_CLOUDWATCH=true
   - AWS_REGION=ap-south-1
   - LOG_GROUP_NAME=/app/logs
   - CONSOLIDATION_SCHEDULE=0/5 * * * ? *  (every 5 minutes)
"""