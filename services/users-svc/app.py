from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from shared.utils.dynamo import users_tbl
from shared.utils.ids import new_id, now_iso

app = FastAPI(title="users-svc")

@app.get("/health")
def health(): return {"ok": True}

class CreateUser(BaseModel):
    handle: str
    name: str
    bio: str | None = None

@app.post("/users")
def create_user(body: CreateUser):
    user_id = new_id()
    item = {"userId": user_id, "handle": body.handle, "name": body.name,
            "bio": body.bio or "", "createdAt": now_iso(), "following": []}
    users_tbl.put_item(Item=item)
    return item

@app.get("/users/{user_id}")
def get_user(user_id: str):
    r = users_tbl.get_item(Key={"userId": user_id})
    if "Item" not in r: raise HTTPException(404, "user not found")
    return r["Item"]

class FollowReq(BaseModel):
    targetUserId: str

@app.post("/users/{user_id}/follow")
def follow(user_id: str, body: FollowReq):
    # append if not exists
    users_tbl.update_item(
        Key={"userId": user_id},
        UpdateExpression="SET following = list_append(if_not_exists(following, :empty), :t)",
        ExpressionAttributeValues={":t":[body.targetUserId], ":empty":[]}
    )
    return {"ok": True}

@app.get("/users/{user_id}/following")
def following(user_id: str):
    r = users_tbl.get_item(Key={"userId": user_id})
    if "Item" not in r: raise HTTPException(404, "user not found")
    return {"following": r["Item"].get("following", [])}
