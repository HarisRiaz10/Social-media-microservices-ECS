import requests, streamlit as st

st.set_page_config(page_title="Social App", layout="wide")
st.title("Social Media (ECS Fargate)")

# USERS_URL = st.secrets.get("USERS_URL","http://users-svc.local/process")  # will override later
# POSTS_URL = st.secrets.get("POSTS_URL","http://posts-svc.local")
# FEED_URL  = st.secrets.get("FEED_URL","http://feed-svc.local")
USERS_URL = "USERS_URL","http://users-svc.local/process"  # will override later
POSTS_URL = "POSTS_URL","http://posts-svc.local"
FEED_URL  = "http://feed-svc.local"
tab1, tab2, tab3 = st.tabs(["Users","Posts","Feed"])

with tab1:
    st.subheader("Create User")
    col1, col2 = st.columns(2)
    with col1:
        handle = st.text_input("Handle", "alice")
        name = st.text_input("Name", "Alice")
        bio = st.text_area("Bio","Hello, world")
    if st.button("Create User"):
        r = requests.post(f"{USERS_URL}/users", json={"handle":handle,"name":name,"bio":bio})
        st.json(r.json())

with tab2:
    st.subheader("Create Post")
    author = st.text_input("AuthorId")
    text = st.text_area("Text")
    file = st.file_uploader("Optional media")
    if st.button("Create Post"):
        hasMedia = file is not None
        filename = file.name if file else None
        r = requests.post(f"{POSTS_URL}/posts", json={"authorId":author, "text":text, "hasMedia":hasMedia, "filename":filename})
        data = r.json()
        st.json(data)
        if hasMedia and "uploadUrl" in data and data["uploadUrl"]:
            # upload file via pre-signed URL
            put = requests.put(data["uploadUrl"], data=file.getvalue(), headers={"Content-Type":"application/octet-stream"})
            st.write("Upload status:", put.status_code)

with tab3:
    st.subheader("Feed")
    viewer = st.text_input("Viewer userId")
    if st.button("Get Feed"):
        r = requests.get(f"{FEED_URL}/feed/{viewer}")
        st.json(r.json())
