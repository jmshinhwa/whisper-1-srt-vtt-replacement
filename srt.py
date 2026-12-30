"""What response_format="srt" did in whisper-1, without whisper-1.

    pip install requests
    export APIFY_TOKEN=...            # console.apify.com > Settings > API & Integrations
    python srt.py interview.mp3       # a file on this computer, up to 300 MB
    python srt.py https://example.com/episode.mp3 vtt
"""
import mimetypes
import os
import sys
import uuid

import requests

API = "https://api.apify.com/v2"
ACTOR = "rulestamp~speech-to-text-audio-video"


def _headers():
    return {"Authorization": "Bearer " + os.environ["APIFY_TOKEN"]}


def _link(path):
    """Put a local file into your own Apify storage. Returns a signed link and the address to delete it again."""
    store = requests.post(f"{API}/key-value-stores", params={"name": "recordings"}, headers=_headers(), timeout=60)
    store.raise_for_status()
    store = store.json()["data"]["id"]
    key = uuid.uuid4().hex + os.path.splitext(path)[1].lower()
    kind = mimetypes.guess_type(path)[0] or "application/octet-stream"
    with open(path, "rb") as file:
        requests.put(f"{API}/key-value-stores/{store}/records/{key}", data=file,
                     headers={**_headers(), "Content-Type": kind}, timeout=900).raise_for_status()
    keys = requests.get(f"{API}/key-value-stores/{store}/keys", params={"prefix": key}, headers=_headers(), timeout=60)
    keys.raise_for_status()
    return keys.json()["data"]["items"][0]["recordPublicUrl"], f"{API}/key-value-stores/{store}/records/{key}"


def transcribe(source, fmt="srt", language="auto"):
    """fmt: "srt", "vtt" or "md". Returns the file as text. One call, up to five minutes of waiting."""
    local = None
    url = source
    if not source.startswith(("http://", "https://")):
        url, local = _link(source)
    try:
        answer = requests.post(f"{API}/acts/{ACTOR}/run-sync", params={"outputRecordKey": f"transcript-1.{fmt}"},
                               headers=_headers(), json={"urls": [url], "language": language}, timeout=330)
    finally:
        if local:
            requests.delete(local, headers=_headers(), timeout=60)
    answer.encoding = "utf-8"
    if answer.status_code >= 400:
        raise RuntimeError(f"No {fmt} came back ({answer.status_code}): {answer.text[:300]}")
    if not answer.text.strip():
        raise RuntimeError(f"No {fmt} came back: the link could not be opened, or nobody speaks in the recording.")
    return answer.text


if __name__ == "__main__":
    print(transcribe(sys.argv[1], *(sys.argv[2:3] or ["srt"])))
