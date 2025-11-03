import os
import json
import boto3
from botocore.exceptions import ClientError

_table = None
_table_name = os.environ.get('TABLE_NAME', 'ServerlessCdkDemo-ServerlessStack-ddb-table')


def get_resource(service):
    return boto3.Session().resource(service)


def get_table(table_name: str):
    global _table
    if _table is None:
        dynamodb = get_resource('dynamodb')
        _table = dynamodb.Table(table_name)
    return _table


def get_list(table):
    try:
        response = table.scan()
        return response['Items']
    except ClientError as e:
        print('Error: ddb scan', e)
        return None


def create_response(status, body):
    return {
        'statusCode': status,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET,POST,OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type'
        },
        'body': json.dumps(body)
    }


def handle(event, context):
    table = get_table(_table_name)
    method = event.get('httpMethod')

    # Handle CORS preflight
    if method == 'OPTIONS':
        return create_response(200, {'message': 'CORS ok'})

    # GET: list all books
    if method == 'GET':
        books = get_list(table)
        return create_response(200, {'status': 'success', 'books': books or []})

    # POST: add a book
    if method == 'POST':
        try:
            body = json.loads(event.get("body", "{}"))
            table.put_item(Item=body)
            return create_response(200, {'status': 'success', 'message': 'Book added', 'book': body})
        except Exception as e:
            return create_response(500, {'status': 'fail', 'error': str(e)})

    # Unsupported HTTP method
    return create_response(400, {'status': 'fail', 'message': 'Unsupported method'})
