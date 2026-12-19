"""
Official LinkedIn REST API Publisher (2026 Versioned Endpoints).
Uses only compliant member scopes (openid, profile, w_member_social):
  1. GET https://api.linkedin.com/v2/userinfo -> urn:li:person:<sub>
  2. POST https://api.linkedin.com/rest/images?action=initializeUpload -> PUT binary
  3. POST https://api.linkedin.com/rest/posts -> image or multiImage
  4. POST https://api.linkedin.com/rest/socialActions/{encodedPostUrn}/comments -> first comment link
"""

import os
import urllib.parse
import requests

CANDIDATE_VERSIONS = ["202611", "202610", "202609", "202606"]


def _headers(token: str, version: str = "202611") -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Linkedin-Version": version,
        "X-Restli-Protocol-Version": "2.0.0",
        "Content-Type": "application/json",
    }


def fetch_member_person_urn(token: str) -> str:
    """Resolve authenticated person URN cleanly via OIDC /v2/userinfo."""
    resp = requests.get(
        "https://api.linkedin.com/v2/userinfo",
        headers={"Authorization": f"Bearer {token}"},
        timeout=20,
    )
    if not resp.ok:
        raise RuntimeError(f"Failed /v2/userinfo ({resp.status_code}): {resp.text[:300]}")
    sub = resp.json().get("sub")
    if not sub:
        raise RuntimeError(f"Missing 'sub' in /v2/userinfo response: {resp.text[:200]}")
    return f"urn:li:person:{sub}"


def _post_with_version_fallback(url: str, token: str, payload: dict) -> requests.Response:
    last_resp: requests.Response | None = None
    for ver in CANDIDATE_VERSIONS:
        resp = requests.post(url, headers=_headers(token, ver), json=payload, timeout=30)
        last_resp = resp
        if resp.status_code != 426:
            return resp
        print(f"[LINKEDIN] Version {ver} returned 426, trying fallback...")
    assert last_resp is not None
    return last_resp


def upload_image(token: str, owner_urn: str, image_path: str) -> str:
    init_resp = _post_with_version_fallback(
        "https://api.linkedin.com/rest/images?action=initializeUpload",
        token,
        {"initializeUploadRequest": {"owner": owner_urn}},
    )
    if not init_resp.ok:
        raise RuntimeError(f"initializeUpload failed ({init_resp.status_code}): {init_resp.text[:300]}")

    value = init_resp.json().get("value", {})
    upload_url = value.get("uploadUrl")
    image_urn = value.get("image")
    if not upload_url or not image_urn:
        raise RuntimeError(f"Unexpected initializeUpload body: {init_resp.text[:300]}")

    with open(image_path, "rb") as f:
        binary = f.read()

    put_resp = requests.put(
        upload_url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/octet-stream",
        },
        data=binary,
        timeout=60,
    )
    if put_resp.status_code not in (200, 201):
        raise RuntimeError(f"Image binary PUT failed ({put_resp.status_code}): {put_resp.text[:300]}")

    return image_urn


def publish_linkedin_post(
    image_paths: list[str],
    caption: str,
    first_comment: str,
) -> dict[str, str]:
    token = os.environ.get("LINKEDIN_ACCESS_TOKEN", "").strip()
    if not token:
        raise RuntimeError("LINKEDIN_ACCESS_TOKEN is missing")

    owner_urn = fetch_member_person_urn(token)
    print(f"[LINKEDIN] Authenticated author: {owner_urn}")

    uploaded_urns = [upload_image(token, owner_urn, path) for path in image_paths]
    print(f"[LINKEDIN] Uploaded {len(uploaded_urns)} image(s)")

    if len(uploaded_urns) >= 2:
        content_block = {
            "multiImage": {
                "images": [{"id": urn} for urn in uploaded_urns]
            }
        }
    else:
        content_block = {
            "media": {
                "id": uploaded_urns[0]
            }
        }

    post_payload = {
        "author": owner_urn,
        "commentary": caption,
        "visibility": "PUBLIC",
        "distribution": {
            "feedDistribution": "MAIN_FEED",
            "targetEntities": [],
            "thirdPartyDistributionChannels": [],
        },
        "content": content_block,
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }

    post_resp = _post_with_version_fallback(
        "https://api.linkedin.com/rest/posts",
        token,
        post_payload,
    )
    if post_resp.status_code not in (200, 201):
        raise RuntimeError(f"LinkedIn post failed ({post_resp.status_code}): {post_resp.text[:400]}")

    post_urn = post_resp.headers.get("x-restli-id") or post_resp.headers.get("X-RestLi-Id") or ""
    print(f"[LINKEDIN PUBLISHED] Post URN={post_urn}")

    # Optional non-fatal first comment containing resource URL
    comment_status = "skipped"
    if post_urn and first_comment:
        try:
            encoded_urn = urllib.parse.quote(post_urn, safe="")
            comment_resp = _post_with_version_fallback(
                f"https://api.linkedin.com/rest/socialActions/{encoded_urn}/comments",
                token,
                {"actor": owner_urn, "message": {"text": first_comment}},
            )
            if comment_resp.status_code in (200, 201):
                comment_status = "posted"
                print("[LINKEDIN COMMENT] Added first-comment resource link")
            else:
                comment_status = f"warn_{comment_resp.status_code}"
                print(f"[WARN] First comment returned {comment_resp.status_code}: {comment_resp.text[:200]}")
        except Exception as exc:
            comment_status = "error"
            print(f"[WARN] First comment failed cleanly: {exc}")

    return {"post_urn": post_urn, "comment_status": comment_status}
