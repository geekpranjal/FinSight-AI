import json
import pyarrow as pa
import pyarrow.csv as csv
import pyarrow.parquet as pq
import io

def lambda_handler(event, context):

    data = {
        "transaction_id": ["TXN001", "TXN002"],
        "amount": [500.0, 750.0],
        "city": ["DELHI", "JAIPUR"]
    }

    table = pa.table(data)

    buffer = io.BytesIO()
    pq.write_table(table, buffer, compression="snappy")

    buffer.seek(0)
    result = pq.read_table(buffer)

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "PyArrow CSV/Parquet test successful",
            "rows": result.num_rows,
            "data": result.to_pydict()
        })
    }