import os
import uuid
from urllib.parse import urlparse, unquote

from dotenv import load_dotenv
from fastapi import UploadFile, HTTPException
from supabase import create_client


load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

BUCKET_NAME = "users"

ALLOWED_TYPES = {
    "image/jpeg": "jpeg",
    "image/jpg": "jpg",
    "image/png": "png",
    "image/bmp": "bmp",
    "image/webp": "webp",
    "image/heic": "heic",
}

ALLOWED_FOLDERS = {"users"}


def get_supabase_client():
    if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
        raise HTTPException(
            status_code=500,
            detail="Supabase configuration is missing"
        )

    return create_client(SUPABASE_URL, SUPABASE_SECRET_KEY)


def save_image(file: UploadFile, folder: str) -> str:
    if folder not in ALLOWED_FOLDERS:
        raise HTTPException(
            status_code=400,
            detail="Folder or model not allowed"
        )

    extension = ALLOWED_TYPES.get(file.content_type)

    if not extension:
        raise HTTPException(
            status_code=415,
            detail="Image format not supported"
        )

    content = file.file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The image file is empty"
        )

    file_name = f"{folder}_{uuid.uuid4().hex}.{extension}"

    try:
        supabase = get_supabase_client()

        supabase.storage.from_(BUCKET_NAME).upload(
            path=file_name,
            file=content,
            file_options={
                "content-type": file.content_type
            }
        )

        return supabase.storage.from_(BUCKET_NAME).get_public_url(
            file_name
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Could not upload image to Supabase"
        )


def delete_image(image_path: str | None) -> None:
    if not image_path:
        return

    try:
        parsed_url = urlparse(image_path)

        expected_prefix = (
            f"{urlparse(SUPABASE_URL).netloc}"
            if SUPABASE_URL else None
        )

        if not expected_prefix or parsed_url.netloc != expected_prefix:
            return

        expected_path = f"/storage/v1/object/public/{BUCKET_NAME}/"

        if not parsed_url.path.startswith(expected_path):
            return

        file_name = unquote(
            parsed_url.path[len(expected_path):]
        )

        if not file_name or "/" in file_name:
            return

        supabase = get_supabase_client()

        supabase.storage.from_(BUCKET_NAME).remove(
            [file_name]
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Could not delete image from Supabase"
        )
