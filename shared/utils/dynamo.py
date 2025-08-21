# shared/utils/dynamo.py
import os
import boto3
from botocore.config import Config

REGION = os.getenv("AWS_REGION")
if not REGION:
    raise RuntimeError("AWS_REGION env var is required")

# Individual table names must be provided by each service via env
USERS_TABLE_NAME = os.getenv("USERS_TABLE")
POSTS_TABLE_NAME = os.getenv("POSTS_TABLE")

_session = boto3.session.Session(region_name=REGION)
_dynamo = _session.resource("dynamodb", config=Config(retries={"max_attempts": 10, "mode": "standard"}))

users_tbl = _dynamo.Table(USERS_TABLE_NAME) if USERS_TABLE_NAME else None
posts_tbl = _dynamo.Table(POSTS_TABLE_NAME) if POSTS_TABLE_NAME else None
