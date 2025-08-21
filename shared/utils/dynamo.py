import os, boto3
REGION = os.getenv("AWS_REGION", "us-east-1")
dynamodb = boto3.resource("dynamodb", region_name=REGION)

USERS_TABLE = os.getenv("USERS_TABLE", "Users")
POSTS_TABLE = os.getenv("POSTS_TABLE", "Posts")
users_tbl = dynamodb.Table(USERS_TABLE)
posts_tbl = dynamodb.Table(POSTS_TABLE)