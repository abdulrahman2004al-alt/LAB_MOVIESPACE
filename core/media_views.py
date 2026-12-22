from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404
from django.views.decorators.http import require_safe


@require_safe
def serve_media(request, filename):
    media_root = Path(settings.MEDIA_ROOT).resolve()
    file_path = (media_root / filename).resolve()

    if not file_path.is_relative_to(media_root):
        raise Http404("File not found.")

    allowed_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
        ".avif": "image/avif",
        ".gif": "image/gif",
    }

    content_type = allowed_types.get(file_path.suffix.lower())

    if not file_path.is_file() or not content_type:
        raise Http404("Image not found.")

    response = FileResponse(
        file_path.open("rb"),
        content_type=content_type,
    )

    response["X-Content-Type-Options"] = "nosniff"
    response["Content-Security-Policy"] = "sandbox; default-src 'none'"

    return response