import os, itertools
from fastapi import FastAPI, HTTPException, Query
from boto3.dynamodb.conditions import Key

# Import tables; expects AWS_REGION, USERS_TABLE, POSTS_TABLE from env
from utils.dynamo import users_tbl, posts_tbl

REQUIRED_ENV = ["AWS_REGION", "USERS_TABLE", "POSTS_TABLE"]
missing = [k for k in REQUIRED_ENV if not os.getenv(k)]
if missing:
    raise RuntimeError(f"Missing required env vars: {missing}")

app = FastAPI(title="feed-svc")

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/feed/{user_id}")
def feed(user_id: str, limit: int = Query(20, ge=1, le=100)):
    u_resp = users_tbl.get_item(Key={"userId": user_id})
    u = u_resp.get("Item")
    if not u:
        raise HTTPException(404, "user not found")
    following = u.get("following", [])
    author_ids = list(set([user_id] + following))  # include self

    batches = []
    per_author = min(limit, 10)
    for aid in author_ids:
        resp = posts_tbl.query(
            KeyConditionExpression=Key("authorId").eq(aid),
            ScanIndexForward=False,
            Limit=per_author
        )
        batches.append(resp.get("Items", []))

    merged = sorted(
        itertools.chain.from_iterable(batches),
        key=lambda x: x.get("createdAt", ""),
        reverse=True
    )
    return {"items": merged[:limit]}
