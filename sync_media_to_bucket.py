import os
from pathlib import Path

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django.setup()

from django.conf import settings
from django.core.files import File
from storages.backends.s3 import S3Storage


def main():
    options = settings.S3_MEDIA_OPTIONS

    required = [
        "access_key",
        "secret_key",
        "bucket_name",
        "endpoint_url",
        "region_name",
    ]

    for name in required:
        if not options.get(name):
            raise RuntimeError(f"Missing storage configuration: {name}")

    storage = S3Storage(**options)

    media_root = Path(settings.MEDIA_ROOT).resolve()

    if not media_root.is_dir():
        raise RuntimeError("Media directory not found.")

    uploaded = 0
    skipped = 0

    for file_path in sorted(media_root.rglob("*")):
        if not file_path.is_file() or file_path.is_symlink():
            continue

        if not file_path.resolve().is_relative_to(media_root):
            continue

        relative_path = file_path.relative_to(media_root).as_posix()

        if storage.exists(relative_path):
            if storage.size(relative_path) != file_path.stat().st_size:
                raise RuntimeError(f"File size mismatch: {relative_path}")

            print(f"Skipped: {relative_path}")
            skipped += 1
            continue

        with file_path.open("rb") as source:
            saved_name = storage.save(relative_path, File(source))

        if saved_name != relative_path:
            raise RuntimeError(f"Unexpected file name: {saved_name}")

        if storage.size(saved_name) != file_path.stat().st_size:
            raise RuntimeError(f"Upload verification failed: {saved_name}")

        print(f"Uploaded: {relative_path}")
        uploaded += 1

    print("\nMigration completed.")
    print(f"Uploaded: {uploaded}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":
    main()