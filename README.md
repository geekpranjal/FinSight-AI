
# FinSight AI – AWS Data Engineering Pipeline

An end-to-end AWS-based data engineering project that processes UPI transaction data through automated validation, transformation, and analytics.

## Architecture

![FinSight AI Architecture](docs/image.png)

## Project Overview

FinSight AI implements a Bronze-Silver-Gold data lake architecture using AWS services.

The pipeline validates raw transaction data, separates invalid records, transforms valid records into optimized Parquet files, and generates analytical datasets using Amazon Athena.

## Technology Stack

- **Cloud:** AWS
- **Storage:** Amazon S3
- **Compute:** AWS Lambda
- **Data Processing:** Python, Pandas, PyArrow
- **Data Format:** CSV, Apache Parquet (Snappy)
- **Analytics:** Amazon Athena, SQL
- **Messaging:** Amazon SQS
- **Monitoring:** Amazon CloudWatch
- **Access Management:** AWS IAM

## Data Pipeline

### 1. Bronze Layer
- Upload raw UPI transaction CSV files to Amazon S3.
- S3 ObjectCreated events trigger the Bronze Validator Lambda.
- Validate required columns, transaction IDs, amounts, timestamps, and transaction statuses.
- Separate valid and invalid records.

### 2. Silver Layer
- Validated CSV files trigger the Silver Transformer Lambda.
- Process transaction data using PyArrow.
- Convert data into Snappy-compressed Parquet.
- Generate transaction_date and transaction_hour columns.
- Store transformed data in the Silver S3 layer.

### 3. Gold Layer
- Query Silver data using Amazon Athena.
- Generate city-level transaction analytics.
- Generate risk-level transaction analytics.
- Store analytical outputs in Parquet format.

## Error Handling and Monitoring

- Amazon SQS Dead Letter Queues for failed asynchronous Lambda invocations.
- Separate Bronze and Silver DLQs.
- Amazon CloudWatch Logs for execution monitoring.
- CloudWatch alarms for Lambda errors.
- IAM execution roles and policies for controlled S3 and SQS access.

## Project Results

- Processed a 10,000-row synthetic UPI dataset.
- Validated transaction records using AWS Lambda.
- Converted cleaned data into Parquet format.
- Queried Silver data using Athena.
- Created city-level and risk-level Gold analytics.
- Verified automated Bronze-to-Silver processing with additional test records.

## S3 Data Lake Structure

```text
FinSight-AI/
├── Bronze/
│   └── upi_transactions/
├── Validated/
│   └── upi_transactions/
├── Rejected/
│   └── upi_transactions/
├── Silver/
│   ├── upi_transactions/
│   └── quarantine/
├── Gold/
│   ├── city_analytics/
│   ├── city_analytics_v2/
│   ├── risk_analytics/
│   └── risk_analytics_v2/
└── athena-results/
```

## Learning Outcomes

- Building event-driven AWS data pipelines.
- Working with S3 event notifications and Lambda.
- Implementing data validation and transformation.
- Understanding Parquet schemas and columnar storage.
- Writing analytical SQL queries in Athena.
- Implementing failure handling using SQS DLQs.
- Monitoring serverless applications using CloudWatch.

## Future Improvements

- Implement reliable DynamoDB-based idempotency.
- Add automated data quality checks.
- Introduce orchestration using AWS Step Functions.
- Build interactive analytics dashboards.
- Automate deployment using AWS infrastructure as code.

## Disclaimer

The UPI dataset is synthetic and intended for educational and portfolio purposes. Risk labels are simulated and do not represent actual fraud detection.

## Author

**Pranjal Singh**

B.Tech – Information Technology

Interested in Data Engineering, AWS, Python, SQL, and Backend Development.
