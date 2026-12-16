import pytest
from cryptography.fernet import Fernet

from app.domain.evidence import MAX_FILE_SIZE_BYTES
from app.infrastructure.storage.local_expense_receipt_storage import (
    LocalExpenseReceiptStorage,
)


@pytest.fixture
def storage(tmp_path):
    return LocalExpenseReceiptStorage(tmp_path, encryption_key=Fernet.generate_key())


def test_receipt_roundtrip_decrypts_original_bytes(storage):
    content = b"%PDF-1.7 sensitive receipt contents"

    receipt = storage.save("receipt.pdf", "application/pdf", content)
    encrypted_path = storage.base_directory / receipt.storage_key

    assert storage.read(receipt.storage_key) == content
    assert content not in encrypted_path.read_bytes()
    assert receipt.checksum.startswith("sha256:")
    assert receipt.size_bytes == len(content)


def test_receipts_use_distinct_generated_keys(storage):
    first_content = b"\x89PNG\r\n\x1a\nfirst"
    second_content = b"\x89PNG\r\n\x1a\nsecond"
    first = storage.save("one.png", "image/png", first_content)
    second = storage.save("two.png", "image/png", second_content)

    assert first.storage_key != second.storage_key
    assert storage.read(first.storage_key) == first_content
    assert storage.read(second.storage_key) == second_content


def test_receipt_filename_is_safe_for_download_headers(storage):
    receipt = storage.save('..\\receipt"\r\n.pdf', "application/pdf", b"%PDF-safe")

    assert "\r" not in receipt.filename
    assert "\n" not in receipt.filename
    assert '"' not in receipt.filename


def test_receipt_rejects_tampered_ciphertext(storage):
    receipt = storage.save("receipt.pdf", "application/pdf", b"%PDF-original")
    blob_path = storage.base_directory / receipt.storage_key
    ciphertext = bytearray(blob_path.read_bytes())
    ciphertext[-1] ^= 1
    blob_path.write_bytes(ciphertext)

    with pytest.raises(ValueError, match="integridade"):
        storage.read(receipt.storage_key)


def test_receipt_rejects_path_traversal_key(storage):
    with pytest.raises(ValueError, match="Identificador"):
        storage.read("../outside.blob")


def test_receipt_rejects_unsupported_or_empty_file(storage):
    with pytest.raises(ValueError, match="Formato"):
        storage.save("receipt.txt", "text/plain", b"text")
    with pytest.raises(ValueError, match="vazio"):
        storage.save("receipt.pdf", "application/pdf", b"")
    with pytest.raises(ValueError, match="corresponde"):
        storage.save("receipt.pdf", "application/pdf", b"not a pdf")


def test_receipt_rejects_file_over_25_mib(storage):
    with pytest.raises(ValueError, match="25 MB"):
        storage.save(
            "large.pdf",
            "application/pdf",
            b"x" * (MAX_FILE_SIZE_BYTES + 1),
        )
