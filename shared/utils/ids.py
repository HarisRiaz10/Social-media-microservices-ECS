import ulid, datetime
def new_id(): return str(ulid.new())
def now_iso(): return datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z"
