import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

BASE_DIR = Path(__file__).resolve().parent

volume_path = os.environ.get("RAILWAY_VOLUME_MOUNT_PATH")

if not volume_path:
    if os.environ.get("RAILWAY_ENVIRONMENT_ID"):
        raise RuntimeError("Railway Volume is not configured.")

    print("Running locally. No storage migration needed.")

else:
    volume = Path(volume_path)

    if not volume.is_dir():
        raise RuntimeError("Storage volume is unavailable.")

    database = volume / "db.sqlite3"
    media = volume / "media"

    if not database.exists():
        with TemporaryDirectory(dir=volume) as temp:
            temp_dir = Path(temp)

            if not media.exists():
                shutil.copytree(
                    BASE_DIR / "media",
                    temp_dir / "media"
                )
                (temp_dir / "media").rename(media)

            shutil.copy2(
                BASE_DIR / "db.sqlite3",
                temp_dir / "db.sqlite3"
            )
            (temp_dir / "db.sqlite3").rename(database)

        print("Initial database and media copied successfully.")

    else:
        print("Existing database preserved.")