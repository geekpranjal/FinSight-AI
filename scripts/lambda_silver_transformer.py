
import json
import boto3
import pyarrow as pa
import pyarrow.csv as csv
import pyarrow.compute as pc
import pyarrow.parquet as pq
import io
import os
from datetime import datetime, timezone

s3 = boto3.client("s3")

BUCKET_NAME = "finsight-ai-data-lake-20261217-4821"

INPUT_PREFIX = "Validated/upi_transactions/"
OUTPUT_PREFIX = "Silver/upi_transactions/"


def lambda_handler(event, context):

    try:
        record = event["Records"][0]

        source_key = record["s3"]["object"]["key"]
        source_key = source_key.replace("+", " ")

        if not source_key.startswith(INPUT_PREFIX):
            raise ValueError("Unexpected input folder")

        if not source_key.lower().endswith(".csv"):
            raise ValueError("Input must be a CSV file")

        print(f"Processing: s3://{BUCKET_NAME}/{source_key}")

        # 1. Download validated CSV from S3
        response = s3.get_object(
            Bucket=BUCKET_NAME,
            Key=source_key
        )

        csv_bytes = response["Body"].read()

        # 2. Read CSV with PyArrow
        table = csv.read_csv(io.BytesIO(csv_bytes))

        # 3. Convert timestamp column
        timestamp_values = pc.strptime(
            table["transaction_timestamp"],
            format="%Y-%m-%d %H:%M:%S",
            unit="us",
            error_is_null=False
        )

        table = table.set_column(
            table.schema.get_field_index("transaction_timestamp"),
            "transaction_timestamp",
            timestamp_values
        )

        # 4. Add transaction_date and transaction_hour
        transaction_date = pc.strftime(
            timestamp_values,
            format="%Y-%m-%d"
        )

        transaction_hour = pc.hour(timestamp_values)

        table = table.append_column(
            "transaction_date",
            transaction_date
        )

        table = table.append_column(
            "transaction_hour",
            transaction_hour
        )

        # 5. Write Parquet into memory
        parquet_buffer = io.BytesIO()

        pq.write_table(
            table,
            parquet_buffer,
            compression="snappy"
        )

        parquet_buffer.seek(0)

        # 6. Upload Parquet to S3 Silver
        source_name = source_key.split("/")[-1].replace(".csv", "")

        output_key = (
            OUTPUT_PREFIX
            + "silver_"
            + source_name
            + "_"
            + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
            + ".parquet"
        )

        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=output_key,
            Body=parquet_buffer.getvalue(),
            ContentType="application/octet-stream"
        )

        print(f"Silver file created: {output_key}")

        return {
            "statusCode": 200,
            "body": json.dumps({
                "status": "SUCCESS",
                "source_file": source_key,
                "total_rows": table.num_rows,
                "output_file": output_key,
                "format": "PARQUET"
            })
        }

    except Exception as error:

        print(f"ERROR: {str(error)}")

        raise
