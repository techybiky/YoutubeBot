# server/upload_module.py

import os
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from dotenv import load_dotenv

load_dotenv()
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
CLIENT_SECRETS_FILE = os.getenv("GOOGLE_OAUTH_CLIENT_SECRETS", "server/client_secret.json")


def get_authenticated_service():
    flow = InstalledAppFlow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        SCOPES
    )
    credentials = flow.run_local_server(port=0, authorization_prompt_message='')
    return build("youtube", "v3", credentials=credentials)


def upload_video(youtube, file_path, title, description="", tags=None, privacyStatus="public", categoryId="22"):

    # --- TITLE FIX ---
    if not title or not str(title).strip():
        print("WARNING: Invalid title. Using fallback.")
        title = "Untitled AI Short | #shorts"

    title = title.strip()[:95]
    print("FINAL TITLE USED:", repr(title))

    body = {
        "snippet": {
            "title": title,
            "description": description or "",
            "tags": tags or [],
            "categoryId": categoryId
        },
        "status": {"privacyStatus": privacyStatus}
    }

    media = MediaFileUpload(file_path, chunksize=-1, resumable=True)

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Uploaded {int(status.progress() * 100)}%")

    print("Upload done. Video id:", response.get("id"))
    return response
