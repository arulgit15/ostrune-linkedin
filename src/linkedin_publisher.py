"""
Official LinkedIn REST API Publisher (2026 Versioned Endpoints).
Supports:
  - Native PDF Document Carousels (POST /rest/documents -> swipeable feed deck)
    with automatic fallback to multiImage PNG upload if Document upload is unavailable.
  - Single Infographic Image Posts (POST /rest/images -> media post).
  - Personal Profile (urn:li:person:<sub>) via w_member_social, plus optional
    Company Page (urn:li:organization:<ID>) when Community Management API
    (w_organization_social) & LINKEDIN_ORG_ID are configured.
  - Clean opt-in first comment (ENABLE_FIRST_COMMENT=true) to avoid 403 noise
    when only Share on LinkedIn (w_member_social) scope is active.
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
        raise RuntimeError(f"initializeUpload (image) failed ({init_resp.status_code}): {init_resp.text[:300]}")

    value = init_resp.json().get("value", {})
    upload_url = value.get("uploadUrl")
    image_urn = value.get("image")
    if not upload_url or not image_urn:
        raise RuntimeError(f"Unexpected image initializeUpload body: {init_resp.text[:300]}")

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


def upload_document(token: str, owner_urn: str, pdf_path: str) -> str:
    init_resp = _post_with_version_fallback(
        "https://api.linkedin.com/rest/documents?action=initializeUpload",
        token,
        {"initializeUploadRequest": {"owner": owner_urn}},
    )
    if not init_resp.ok:
        raise RuntimeError(f"initializeUpload (document) failed ({init_resp.status_code}): {init_resp.text[:300]}")

    value = init_resp.json().get("value", {})
    upload_url = value.get("uploadUrl")
    doc_urn = value.get("document")
    if not upload_url or not doc_urn:
        raise RuntimeError(f"Unexpected document initializeUpload body: {init_resp.text[:300]}")

    with open(pdf_path, "rb") as f:
        binary = f.read()

    put_resp = requests.put(
        upload_url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/pdf",
        },
        data=binary,
        timeout=60,
    )
    if put_resp.status_code not in (200, 201):
        raise RuntimeError(f"Document binary PUT failed ({put_resp.status_code}): {put_resp.text[:300]}")

    return doc_urn


def _publish_for_author(
    token: str,
    owner_urn: str,
    image_paths: list[str],
    caption: str,
    first_comment: str,
    pdf_path: str | None = None,
    doc_title: str = "Ostrune Digital Guide",
    enable_comment: bool = False,
) -> dict[str, str]:
    content_block: dict | None = None
    media_mode = "image"

    if pdf_path and os.path.exists(pdf_path):
        try:
            doc_urn = upload_document(token, owner_urn, pdf_path)
            print(f"[LINKEDIN] Uploaded native PDF carousel: {doc_urn}")
            content_block = {
                "media": {
                    "title": doc_title[:120],
                    "id": doc_urn,
                }
            }
            media_mode = "document_pdf"
        except Exception as exc:
            print(f"[LINKEDIN] Document PDF upload unavailable ({exc}); falling back to multiImage PNGs")

    if content_block is None:
        uploaded_urns = [upload_image(token, owner_urn, path) for path in image_paths]
        print(f"[LINKEDIN] Uploaded {len(uploaded_urns)} image(s)")
        if len(uploaded_urns) >= 2:
            content_block = {
                "multiImage": {
                    "images": [{"id": urn} for urn in uploaded_urns]
                }
            }
            media_mode = "multiImage"
        else:
            content_block = {
                "media": {
                    "id": uploaded_urns[0]
                }
            }
            media_mode = "single_image"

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
    print(f"[LINKEDIN PUBLISHED] ({media_mode}) {owner_urn} -> Post URN={post_urn}")

    comment_status = "disabled"
    if enable_comment and post_urn and first_comment:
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

    return {"post_urn": post_urn, "comment_status": comment_status, "media_mode": media_mode}


def publish_linkedin_post(
    image_paths: list[str],
    caption: str,
    first_comment: str,
    pdf_path: str | None = None,
    doc_title: str = "Ostrune Digital Guide",
) -> dict[str, str]:
    token = os.environ.get("LINKEDIN_ACCESS_TOKEN", "").strip()
    if not token:
        raise RuntimeError("LINKEDIN_ACCESS_TOKEN is missing")

    target_mode = os.environ.get("PUBLISH_TARGET", "personal").strip().lower()
    org_raw = os.environ.get("LINKEDIN_ORG_ID", "").strip()
    enable_comment = os.environ.get("ENABLE_FIRST_COMMENT", "false").strip().lower() == "true"

    authors: list[tuple[str, str]] = []
    if target_mode in ("personal", "both"):
        person_urn = fetch_member_person_urn(token)
        print(f"[LINKEDIN] Authenticated author: {person_urn}")
        authors.append(("personal", person_urn))

    if target_mode in ("company", "both"):
        if not org_raw:
            raise RuntimeError("PUBLISH_TARGET includes 'company' but LINKEDIN_ORG_ID secret is not set")
        org_urn = org_raw if org_raw.startswith("urn:li:organization:") else f"urn:li:organization:{org_raw}"
        authors.append(("company", org_urn))

    if not authors:
        raise RuntimeError(f"Invalid PUBLISH_TARGET '{target_mode}'. Use personal, company, or both.")

    primary_result: dict[str, str] = {}
    for role, owner_urn in authors:
        try:
            res = _publish_for_author(
                token=token,
                owner_urn=owner_urn,
                image_paths=image_paths,
                caption=caption,
                first_comment=first_comment,
                pdf_path=pdf_path,
                doc_title=doc_title,
                enable_comment=enable_comment,
            )
            if not primary_result:
                primary_result = res
            else:
                primary_result[f"{role}_post_urn"] = res.get("post_urn", "")
        except Exception as exc:
            if role == "company" and target_mode == "both":
                print(f"[WARN] Company page publish skipped ({exc}). Personal post succeeded.")
                primary_result["company_status"] = "skipped_missing_org_scope"
            else:
                raise

    return primary_result
