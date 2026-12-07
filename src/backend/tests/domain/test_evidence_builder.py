import hashlib
from uuid import uuid4
import pytest

from app.domain.evidence import (
    CorruptedFileError,
    Evidence,
    EvidenceBuilder,
    FileTooLargeError,
    UnsupportedFileTypeError,
)


def test_evidence_builder_minimal_valid():
    dossier_id = uuid4()
    content = b"fake pdf content"
    evidence = (
        Evidence.builder()
        .for_dossier(dossier_id)
        .uploaded_by("perito@investicore.com")
        .with_file("laudo.pdf", content, "application/pdf")
        .build()
    )

    assert evidence.dossier_id == dossier_id
    assert evidence.filename == "laudo.pdf"
    assert evidence.content_type == "application/pdf"
    assert evidence.content == content
    assert evidence.uploaded_by == "perito@investicore.com"
    assert evidence.checksum == hashlib.sha256(content).hexdigest()
    assert evidence.verify_integrity() is True
    assert len(evidence.custody_log) == 1
    assert evidence.custody_log[0].action == "uploaded"


def test_evidence_builder_custom_custody_log():
    dossier_id = uuid4()
    content = b"fake image bytes"
    evidence = (
        Evidence.builder()
        .for_dossier(dossier_id)
        .uploaded_by("perito@investicore.com")
        .with_filename("foto.png")
        .with_content(content)
        .with_content_type("image/png")
        .add_custody_entry(action="coletado_em_campo", performed_by="agente_silva")
        .add_custody_entry(action="recebido_laboratorio", performed_by="perito_costa")
        .build()
    )

    assert len(evidence.custody_log) == 2
    assert evidence.custody_log[0].action == "coletado_em_campo"
    assert evidence.custody_log[0].performed_by == "agente_silva"
    assert evidence.custody_log[1].action == "recebido_laboratorio"
    assert evidence.custody_log[1].performed_by == "perito_costa"


def test_evidence_builder_requires_dossier():
    builder = (
        Evidence.builder()
        .uploaded_by("perito@investicore.com")
        .with_file("foto.png", b"123", "image/png")
    )
    with pytest.raises(ValueError, match="O ID do dossiê é obrigatório"):
        builder.build()


def test_evidence_builder_requires_uploaded_by():
    builder = (
        Evidence.builder()
        .for_dossier(uuid4())
        .with_file("foto.png", b"123", "image/png")
    )
    with pytest.raises(ValueError, match="O responsável pelo envio da evidência é obrigatório"):
        builder.build()


def test_evidence_builder_validates_file_type():
    builder = (
        Evidence.builder()
        .for_dossier(uuid4())
        .uploaded_by("perito@investicore.com")
        .with_file("script.exe", b"binary", "application/x-msdownload")
    )
    with pytest.raises(UnsupportedFileTypeError):
        builder.build()


def test_evidence_builder_validates_corrupted_empty_file():
    builder = (
        Evidence.builder()
        .for_dossier(uuid4())
        .uploaded_by("perito@investicore.com")
        .with_file("vazio.pdf", b"", "application/pdf")
    )
    with pytest.raises(CorruptedFileError):
        builder.build()
