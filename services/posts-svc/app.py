import os
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from utils.dynamo import posts_tbl
from utils.ids import new_id, now_iso
import boto3

REQUIRED_ENV = ["AWS_REGION", "POSTS_TABLE", "MEDIA_BUCKET"]
missing = [k for k in REQUIRED_ENV if not os.getenv(k)]
if missing:
    raise RuntimeError(f"Missing required env vars: {missing}")

REGION = os.getenv("AWS_REGION")
MEDIA_BUCKET = os.getenv("MEDIA_BUCKET")

s3 = boto3.client("s3", region_name=REGION)

app = FastAPI(title="posts-svc")

@app.get("/health")
def health():
    return {"ok": True}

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
    upload_url = None
    if body.hasMedia:
        if not body.filename:
            raise HTTPException(400, "filename required when hasMedia=true")
        media_key = f"media/{body.authorId}/{post_id}/{body.filename}"
        upload_url = s3.generate_presigned_url(
            "put_object",
            Params={"Bucket": MEDIA_BUCKET, "Key": media_key, "ContentType": "application/octet-stream"},
            ExpiresIn=3600
        )

    item = {
        "authorId": body.authorId,
        "createdAt": created,
        "postId": post_id,
        "GSI1PK": post_id,       # for lookup-by-postId via GSI1
        "GSI1SK": body.authorId,
        "text": body.text,
        "mediaKey": media_key or "",
        "likes": 0
    }
    posts_tbl.put_item(Item=item)
    return {"postId": post_id, "createdAt": created, "mediaKey": media_key, "uploadUrl": upload_url}
