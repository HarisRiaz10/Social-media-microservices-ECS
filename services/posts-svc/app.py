import os
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from utils.dynamo import posts_tbl
from utils.ids import new_id, now_iso
import boto3

S3_BUCKET = os.getenv("MEDIA_BUCKET", "social-media-lab-bucket")
REGION = os.getenv("AWS_REGION", "us-east-1")
s3 = boto3.client("s3", region_name=REGION)



app = FastAPI(title="posts-svc")

@app.get("/health")
def health(): return {"ok": True}

class CreatePost(BaseModel):
    authorId: str
    text: str
    hasMedia: bool = False
    filename: str | None = None

@app.post("/posts")
def create_post(body: CreatePost):
    post_id = new_id()
    created = now_iso()
    media_key = None
    presign = None
    if body.hasMedia:
        if not body.filename:
            raise HTTPException(400, "filename required when hasMedia=true")
        media_key = f"media/{body.authorId}/{post_id}/{body.filename}"
        presign = s3.generate_presigned_url(
            "put_object",
            Params={"Bucket": S3_BUCKET, "Key": media_key, "ContentType": "application/octet-stream"},
            ExpiresIn=3600
        )
    item = {"authorId": body.authorId, "createdAt": created, "postId": post_id,
            "text": body.text, "mediaKey": media_key or "", "likes": 0}
    posts_tbl.put_item(Item=item)
    return {"postId": post_id, "createdAt": created, "mediaKey": media_key, "uploadUrl": presign}

@app.get("/posts/{post_id}")
def get_post(post_id: str):
    # Query by GSI1: postId -> authorId
    resp = posts_tbl.query(
        IndexName="GSI1",
        KeyConditionExpression="#gpk = :pid",
        ExpressionAttributeNames={"#gpk":"GSI1PK"},
        ExpressionAttributeValues={":pid": post_id}
    )
    items = resp.get("Items", [])
    if not items:
        raise HTTPException(404, "post not found")
    return items[0]

@app.get("/posts/by/{author_id}")
def by_author(author_id: str, limit: int = Query(20, ge=1, le=100), cursor: str | None = None):
    kwargs = dict(
        KeyConditionExpression="authorId = :a",
        ExpressionAttributeValues={":a": author_id},
        ScanIndexForward=False, Limit=limit
    )
    if cursor:
        kwargs["ExclusiveStartKey"] = {"authorId": author_id, "createdAt": cursor}
    resp = posts_tbl.query(**kwargs)
    return {"items": resp.get("Items", []), "cursor": resp.get("LastEvaluatedKey", {}).get("createdAt")}
