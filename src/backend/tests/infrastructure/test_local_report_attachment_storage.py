import pytest
from cryptography.fernet import Fernet

from app.application.ports.diligence_report_repository import StoredAttachment
from app.domain.evidence import MAX_FILE_SIZE_BYTES
from app.infrastructure.storage.local_report_attachment_storage import (
    LocalReportAttachmentStorage,
)


def _storage(tmp_path):
    return LocalReportAttachmentStorage(tmp_path, encryption_key=Fernet.generate_key())


def test_local_storage_uses_generated_key_and_reads_immutable_attachment(tmp_path):
    storage = _storage(tmp_path)

    attachment = storage.save(None, "../../private/photo.jpg", "image/jpeg", b"pixels")

    assert isinstance(attachment, StoredAttachment)
    assert "private" not in attachment.storage_key
    assert storage.read(attachment.storage_key) == b"pixels"
    assert attachment.checksum.startswith("sha256:")
    assert (tmp_path / attachment.storage_key).is_file()


def test_attachment_is_encrypted_on_disk(tmp_path):
    storage = _storage(tmp_path)
    content = b"%PDF-1.7 sensitive diligence evidence"

    attachment = storage.save(None, "evidence.pdf", "application/pdf", content)

    assert content not in (tmp_path / attachment.storage_key).read_bytes()
    assert storage.read(attachment.storage_key) == content


def test_attachment_rejects_tampered_ciphertext(tmp_path):
    storage = _storage(tmp_path)
    attachment = storage.save(None, "photo.jpg", "image/jpeg", b"pixels")
    blob_path = tmp_path / attachment.storage_key
    ciphertext = bytearray(blob_path.read_bytes())
    ciphertext[-1] ^= 1
    blob_path.write_bytes(ciphertext)

    with pytest.raises(ValueError, match="integridade"):
        storage.read(attachment.storage_key)


def test_attachment_written_with_another_key_cannot_be_read(tmp_path):
    attachment = _storage(tmp_path).save(None, "photo.jpg", "image/jpeg", b"pixels")

    with pytest.raises(ValueError, match="integridade"):
        _storage(tmp_path).read(attachment.storage_key)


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
    storage = _storage(tmp_path)

    with pytest.raises(ValueError):
        storage.save(None, filename, content_type, content)

    assert list(tmp_path.rglob("*")) == []


def test_local_storage_deletes_only_the_generated_attachment(tmp_path):
    storage = _storage(tmp_path)
    attachment = storage.save(None, "voice.ogg", "audio/ogg", b"audio")

    storage.delete(attachment.storage_key)

    assert not (tmp_path / attachment.storage_key).exists()
