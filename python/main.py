from __future__ import annotations

import argparse
from pathlib import Path
import json

import requests


API_URL = "https://cococloud-drive.com/api/v1/uploads"
DEFAULT_TOKEN = "1111" 
DEFAULT_FILE = Path("/path/to/file/you/want/to/upload")


def upload(
    token: str,
    file_path: Path,
    auto_delete: bool,
    password: str | None,
    verify_tls: bool,
    download_limit: int | None = None,
    view_limit: int | None = None,
    self_destruct: bool = False,
    is_encrypted: bool = False,
    encryption_meta: dict | None = None,
) -> requests.Response:
    data = {
        "upload_auto_delete": "1" if auto_delete else "0",
    }
    if password:
        data["password"] = password
    
    if download_limit:
        data["download_limit"] = str(download_limit)
    if view_limit:
        data["view_limit"] = str(view_limit)
    if self_destruct:
        data["self_destruct"] = "1"
    
    if is_encrypted:
        data["is_encrypted"] = "1"
        if encryption_meta:
            data["encryption_meta"] = json.dumps(encryption_meta)

    with file_path.open("rb") as file_handle:
        files = {"file": file_handle}
        headers = {"Authorization": f"Bearer {token}"}
        return requests.post(
            API_URL,
            headers=headers,
            files=files,
            data=data,
            timeout=60,
            verify=verify_tls,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload a file to cococloud-drive")
    parser.add_argument(
        "-t",
        "--token",
        default=DEFAULT_TOKEN,
        help="API token (defaults to the hard-coded value)",
    )
    parser.add_argument(
        "-f",
        "--file",
        type=Path,
        default=DEFAULT_FILE,
        help="Path to the file to upload (defaults to the hard-coded path)",
    )
    parser.add_argument("--password", default=None, help="Optional password for the upload")
    parser.add_argument(
        "--auto-delete",
        action="store_true",
        help="Set upload_auto_delete=1 (default is 0)",
    )
    parser.add_argument(
        "--insecure",
        action="store_true",
        help="Disable TLS certificate verification (only use if you trust the target)",
    )
    parser.add_argument("--download-limit", type=int, help="Limit number of downloads")
    parser.add_argument("--view-limit", type=int, help="Limit number of views")
    parser.add_argument(
        "--self-destruct", 
        action="store_true", 
        help="Self-destruct after first download"
    )

    args = parser.parse_args()

    response = upload(
        token=args.token,
        file_path=args.file,
        auto_delete=args.auto_delete,
        password=args.password,
        verify_tls=not args.insecure,
        download_limit=args.download_limit,
        view_limit=args.view_limit,
        self_destruct=args.self_destruct,
    )
    print(response.status_code)
    print(response.text)


if __name__ == "__main__":
    main()
