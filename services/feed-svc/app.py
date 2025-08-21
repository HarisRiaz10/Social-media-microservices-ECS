from fastapi import FastAPI, HTTPException, Query
from utils.dynamo import users_tbl, posts_tbl
from boto3.dynamodb.conditions import Key
from typing import List
import itertools

app = FastAPI(title="feed-svc")

@app.get("/health")
def health(): return {"ok": True}

@app.get("/feed/{user_id}")
def feed(user_id: str, limit: int = Query(20, ge=1, le=100)):
    u = users_tbl.get_item(Key={"userId": user_id}).get("Item")
    if not u: raise HTTPException(404, "user not found")
    following: List[str] = u.get("following", [])
    author_ids = list(set([user_id] + following))  # include self
    # Query latest N per author, then merge by createdAt desc
    batches = []
    for aid in author_ids:
        resp = posts_tbl.query(KeyConditionExpression=Key("authorId").eq(aid),
                               ScanIndexForward=False, Limit=min(limit, 10))
        batches.append(resp.get("Items", []))
    merged = sorted(itertools.chain.from_iterable(batches), key=lambda x: x["createdAt"], reverse=True)
    return {"items": merged[:limit]}
