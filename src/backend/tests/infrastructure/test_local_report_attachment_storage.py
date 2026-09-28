import pytest

from app.application.ports.diligence_report_repository import StoredAttachment
from app.domain.evidence import MAX_FILE_SIZE_BYTES
from app.infrastructure.storage.local_report_attachment_storage import (
    LocalReportAttachmentStorage,
)


def test_local_storage_uses_generated_key_and_reads_immutable_attachment(tmp_path):
    storage = LocalReportAttachmentStorage(tmp_path)

    attachment = storage.save(None, "../../private/photo.jpg", "image/jpeg", b"pixels")

    assert isinstance(attachment, StoredAttachment)
    assert "private" not in attachment.storage_key
    assert storage.read(attachment.storage_key) == b"pixels"
    assert attachment.checksum.startswith("sha256:")
    assert (tmp_path / attachment.storage_key).is_file()


@pytest.mark.parametrize(
    ("filename", "content_type", "content"),
    [
        ("empty.jpg", "image/jpeg", b""),
        ("script.exe", "application/x-msdownload", b"not allowed"),
        ("oversized.jpg", "image/jpeg", b"x" * (MAX_FILE_SIZE_BYTES + 1)),
    ],
    ids=["empty-file", "unsupported-type", "oversized-file"],
)
def test_local_storage_rejects_invalid_uploads_without_writing(tmp_path, filename, content_type, content):
    storage = LocalReportAttachmentStorage(tmp_path)

    with pytest.raises(ValueError):
        storage.save(None, filename, content_type, content)

    assert list(tmp_path.rglob("*")) == []


def test_local_storage_deletes_only_the_generated_attachment(tmp_path):
    storage = LocalReportAttachmentStorage(tmp_path)
    attachment = storage.save(None, "voice.ogg", "audio/ogg", b"audio")

    storage.delete(attachment.storage_key)

    assert not (tmp_path / attachment.storage_key).exists()
