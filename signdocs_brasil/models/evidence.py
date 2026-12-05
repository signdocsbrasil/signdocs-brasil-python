"""Evidence and verification data models."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class EvidenceSigner:
    """Signer information within evidence."""

    name: str
    user_external_id: str
    cpf: str | None = None
    cnpj: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EvidenceSigner:
        return cls(
            name=data["name"],
            user_external_id=data["userExternalId"],
            cpf=data.get("cpf"),
            cnpj=data.get("cnpj"),
        )


@dataclass
class EvidenceDocument:
    """Document information within evidence."""

    hash: str
    filename: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EvidenceDocument:
        return cls(
            hash=data["hash"],
            filename=data["filename"],
        )


@dataclass
class EvidenceStep:
    """A step record within evidence."""

    type: str
    status: str
    completed_at: str | None = None
    result: dict[str, Any] | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EvidenceStep:
        return cls(
            type=data["type"],
            status=data["status"],
            completed_at=data.get("completedAt"),
            result=data.get("result"),
        )


@dataclass
class Evidence:
    """Complete evidence record for a transaction."""

    tenant_id: str
    transaction_id: str
    evidence_id: str
    status: str
    signer: EvidenceSigner
    steps: list[EvidenceStep]
    created_at: str
    document: EvidenceDocument | None = None
    completed_at: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Evidence:
        return cls(
            tenant_id=data["tenantId"],
            transaction_id=data["transactionId"],
            evidence_id=data["evidenceId"],
            status=data["status"],
            signer=EvidenceSigner.from_dict(data["signer"]),
            steps=[EvidenceStep.from_dict(s) for s in data.get("steps", [])],
            created_at=data["createdAt"],
            document=(
                EvidenceDocument.from_dict(data["document"]) if data.get("document") else None
            ),
            completed_at=data.get("completedAt"),
        )


@dataclass
class VerifyDocumentRequest:
    """Request to verify whether a PDF already carries signatures.

    Attributes:
        content: Base64-encoded PDF bytes (required).
        filename: Optional original filename, used only for diagnostics.
        validate: When ``True``, each signature is validated (integrity,
            chain to an ICP-Brasil root, certificate validity at signing time,
            CRL revocation). Contracted separately: tenants without it get
            403. Consumes the ``signatureValidations`` quota instead of
            ``verification``. Omitted from the request when ``None``.
        check_revocation: Whether to check CRL revocation (server default
            ``True``). Only allowed together with ``validate=True``; the
            server returns 400 otherwise. Omitted from the request when
            ``None``.
    """

    content: str
    filename: str | None = None
    validate: bool | None = None
    check_revocation: bool | None = None

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {"content": self.content}
        if self.filename is not None:
            result["filename"] = self.filename
        if self.validate is not None:
            result["validate"] = self.validate
        if self.check_revocation is not None:
            result["checkRevocation"] = self.check_revocation
        return result


@dataclass
class SignatureValidation:
    """ICP-Brasil validation result for one signature.

    Present only when the request set ``validate=True``. Enum-like fields are
    plain strings so that new server values never break deserialization.

    Attributes:
        status: ``"VALID"``, ``"INVALID"`` or ``"INDETERMINATE"``.
        reasons: Open set of reason codes (e.g. ``"DIGEST_MISMATCH"``,
            ``"NOT_ICP_BRASIL"``, ``"CERTIFICATE_REVOKED"``,
            ``"REVOCATION_UNKNOWN"``).
        integrity: ``"VALID"``, ``"INVALID"`` or ``"UNKNOWN"``.
        certificate_chain: ``"ICP_BRASIL"``, ``"NOT_ICP_BRASIL"``,
            ``"INCOMPLETE"`` or ``"UNKNOWN"``.
        certificate_valid_at_signing_time: Whether the signer certificate was
            valid at the claimed signing time, or ``None`` if unknown.
        revocation: ``"GOOD"``, ``"REVOKED"``, ``"UNKNOWN"`` or
            ``"NOT_CHECKED"``.
        signing_time: ISO 8601 signing time claimed by the signer (not a
            timestamp), or ``None``.
        covers_whole_document: Whether the signature covers the whole file.
        has_timestamp: Whether an RFC 3161 timestamp token is present (the
            token itself is not validated).
        revoked_at: ISO 8601 revocation time, only when ``revocation`` is
            ``"REVOKED"``.
    """

    status: str
    reasons: list[str]
    integrity: str
    certificate_chain: str
    certificate_valid_at_signing_time: bool | None
    revocation: str
    signing_time: str | None
    covers_whole_document: bool
    has_timestamp: bool
    revoked_at: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SignatureValidation:
        valid_at = data.get("certificateValidAtSigningTime")
        return cls(
            status=data["status"],
            reasons=list(data.get("reasons") or []),
            integrity=data["integrity"],
            certificate_chain=data["certificateChain"],
            certificate_valid_at_signing_time=None if valid_at is None else bool(valid_at),
            revocation=data["revocation"],
            signing_time=data.get("signingTime"),
            covers_whole_document=bool(data["coversWholeDocument"]),
            has_timestamp=bool(data["hasTimestamp"]),
            revoked_at=data.get("revokedAt"),
        )


@dataclass
class DocumentValidation:
    """Document-level ICP-Brasil validation summary.

    Present only when the request set ``validate=True``.

    Attributes:
        status: ``"VALID"``, ``"INVALID"`` or ``"INDETERMINATE"``.
        reasons: Open set of reason codes (e.g. ``"NO_SIGNATURES"``,
            ``"MODIFIED_AFTER_LAST_SIGNATURE"``).
        valid_signatures: Number of signatures with status ``VALID``.
        invalid_signatures: Number of signatures with status ``INVALID``.
        indeterminate_signatures: Number of signatures with status
            ``INDETERMINATE``.
        modified_after_last_signature: Whether bytes were appended after the
            last signature.
        revocation_checked: Whether CRL revocation was checked.
    """

    status: str
    reasons: list[str]
    valid_signatures: int
    invalid_signatures: int
    indeterminate_signatures: int
    modified_after_last_signature: bool
    revocation_checked: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DocumentValidation:
        return cls(
            status=data["status"],
            reasons=list(data.get("reasons") or []),
            valid_signatures=int(data["validSignatures"]),
            invalid_signatures=int(data["invalidSignatures"]),
            indeterminate_signatures=int(data["indeterminateSignatures"]),
            modified_after_last_signature=bool(data["modifiedAfterLastSignature"]),
            revocation_checked=bool(data["revocationChecked"]),
        )


@dataclass
class DetectedSignature:
    """A single signature detected inside a verified PDF.

    Attributes:
        method: High-level detection method reported by the API.
        type: Signature type. One of ``"pades"``, ``"pkcs7"``, ``"legacy"``,
            or ``"digital_certificate"``.
        confidence: Detection confidence in the ``[0.0, 1.0]`` range.
        sub_filter: PDF signature ``/SubFilter`` value, when available
            (e.g. ``"adbe.pkcs7.detached"``).
        filter: PDF signature ``/Filter`` value, when available.
        validation: ICP-Brasil validation result, present only when the
            request set ``validate=True``.
    """

    method: str
    type: str
    confidence: float
    sub_filter: str | None = None
    filter: str | None = None
    validation: SignatureValidation | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DetectedSignature:
        validation = data.get("validation")
        return cls(
            method=data["method"],
            type=data["type"],
            confidence=float(data["confidence"]),
            sub_filter=data.get("subFilter"),
            filter=data.get("filter"),
            validation=SignatureValidation.from_dict(validation) if validation else None,
        )


@dataclass
class VerifyDocumentResponse:
    """Response from verifying whether a PDF is already signed.

    ``validation`` is the document-level ICP-Brasil summary, present only when
    the request set ``validate=True``. The response never contains signer
    identity.
    """

    signed: bool
    signature_count: int
    signatures: list[DetectedSignature]
    checked_at: str
    validation: DocumentValidation | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VerifyDocumentResponse:
        return cls(
            signed=bool(data["signed"]),
            signature_count=int(data["signatureCount"]),
            signatures=[
                DetectedSignature.from_dict(s) for s in data.get("signatures", [])
            ],
            checked_at=data["checkedAt"],
            validation=(
                DocumentValidation.from_dict(data["validation"])
                if data.get("validation")
                else None
            ),
        )


@dataclass
class VerificationSigner:
    """Signer information within a verification response."""

    display_name: str
    cpf_cnpj: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VerificationSigner:
        return cls(
            display_name=data["displayName"],
            cpf_cnpj=data.get("cpfCnpj"),
        )


@dataclass
class VerificationResponse:
    """Response from verifying evidence."""

    evidence_id: str
    status: str
    transaction_id: str
    purpose: str
    document_hash: str
    evidence_hash: str
    policy: str
    steps: list[dict[str, Any]]
    signer: VerificationSigner
    tenant_name: str
    created_at: str
    completed_at: str | None = None
    tenant_cnpj: str | None = None
    envelope_id: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VerificationResponse:
        return cls(
            evidence_id=data["evidenceId"],
            status=data["status"],
            transaction_id=data["transactionId"],
            purpose=data["purpose"],
            document_hash=data["documentHash"],
            evidence_hash=data["evidenceHash"],
            policy=data["policy"],
            steps=data.get("steps", []),
            signer=VerificationSigner.from_dict(data["signer"]),
            tenant_name=data["tenantName"],
            created_at=data["createdAt"],
            completed_at=data.get("completedAt"),
            tenant_cnpj=data.get("tenantCnpj"),
            envelope_id=data.get("envelopeId"),
        )


@dataclass
class VerificationDownloadItem:
    """A single download entry with URL and filename."""

    url: str
    filename: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VerificationDownloadItem:
        return cls(
            url=data["url"],
            filename=data["filename"],
        )

    @classmethod
    def from_optional(cls, data: dict[str, Any] | None) -> VerificationDownloadItem | None:
        if data is None:
            return None
        return cls.from_dict(data)


@dataclass
class VerificationDownloads:
    """Nested download URLs for verification artifacts.

    Attributes:
        original_document: Original document uploaded by the client. Only
            present after the transaction reaches ``COMPLETED`` (otherwise
            ``None``).
        evidence_pack: Evidence pack (``.p7m``).
        final_pdf: Final PDF with visual signature stamp.
        signed_signature: Detached PKCS#7 / CMS (``.p7s``) for digital-cert
            signing of non-PDF documents. Only emitted by the API for
            **standalone signing sessions** (single-signer); always ``None``
            for evidences that belong to a multi-signer envelope — use
            :meth:`VerificationResource.verify_envelope` to fetch the
            consolidated envelope-level ``.p7s`` instead.
    """

    original_document: VerificationDownloadItem | None
    evidence_pack: VerificationDownloadItem | None
    final_pdf: VerificationDownloadItem | None
    signed_signature: VerificationDownloadItem | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VerificationDownloads:
        return cls(
            original_document=VerificationDownloadItem.from_optional(data.get("originalDocument")),
            evidence_pack=VerificationDownloadItem.from_optional(data.get("evidencePack")),
            final_pdf=VerificationDownloadItem.from_optional(data.get("finalPdf")),
            signed_signature=VerificationDownloadItem.from_optional(data.get("signedSignature")),
        )


@dataclass
class VerificationDownloadsResponse:
    """Download URLs for verification artifacts."""

    evidence_id: str
    downloads: VerificationDownloads
    #: ``True`` when the evidence belongs to a signer-confidential envelope;
    #: ``downloads.final_pdf`` is then always ``None``.
    signer_confidentiality: bool | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VerificationDownloadsResponse:
        return cls(
            evidence_id=data["evidenceId"],
            downloads=VerificationDownloads.from_dict(data["downloads"]),
            signer_confidentiality=data.get("signerConfidentiality"),
        )


@dataclass
class EnvelopeVerificationSigner:
    """A single signer entry within an envelope verification response."""

    signer_index: int
    display_name: str
    status: str
    cpf_cnpj: str | None = None
    policy_profile: str | None = None
    evidence_id: str | None = None
    completed_at: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EnvelopeVerificationSigner:
        return cls(
            signer_index=int(data["signerIndex"]),
            display_name=data["displayName"],
            status=data["status"],
            cpf_cnpj=data.get("cpfCnpj"),
            policy_profile=data.get("policyProfile"),
            evidence_id=data.get("evidenceId"),
            completed_at=data.get("completedAt"),
        )


@dataclass
class EnvelopeVerificationDownloads:
    """Consolidated download URLs for an envelope.

    Attributes:
        combined_signed_pdf: PDF with all signatures embedded (PDF
            envelopes only).
        consolidated_signature: Consolidated PKCS#7 / CMS detached
            (``.p7s``) containing every signer's ``SignerInfo`` (non-PDF
            envelopes only). Promoted on completion of the final signer.
    """

    combined_signed_pdf: VerificationDownloadItem | None = None
    consolidated_signature: VerificationDownloadItem | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EnvelopeVerificationDownloads:
        return cls(
            combined_signed_pdf=VerificationDownloadItem.from_optional(data.get("combinedSignedPdf")),
            consolidated_signature=VerificationDownloadItem.from_optional(data.get("consolidatedSignature")),
        )


def _optional_int(value: Any) -> int | None:
    return int(value) if value is not None else None


@dataclass
class EnvelopeVerificationResponse:
    """Public verification response for a multi-signer envelope.

    When ``signer_confidentiality`` is ``True`` the API omits the signer
    count, completed count, signers and downloads: ``total_signers`` and
    ``completed_sessions`` are then ``None``, ``signers`` is empty and
    ``downloads`` is ``None``.
    """

    envelope_id: str
    status: str
    signing_mode: str
    total_signers: int | None
    completed_sessions: int | None
    document_hash: str
    signers: list[EnvelopeVerificationSigner]
    created_at: str
    tenant_name: str | None = None
    tenant_cnpj: str | None = None
    downloads: EnvelopeVerificationDownloads | None = None
    completed_at: str | None = None
    signer_confidentiality: bool | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EnvelopeVerificationResponse:
        return cls(
            envelope_id=data["envelopeId"],
            status=data["status"],
            signing_mode=data["signingMode"],
            total_signers=_optional_int(data.get("totalSigners")),
            completed_sessions=_optional_int(data.get("completedSessions")),
            document_hash=data["documentHash"],
            signers=[EnvelopeVerificationSigner.from_dict(s) for s in data.get("signers", [])],
            created_at=data["createdAt"],
            tenant_name=data.get("tenantName"),
            tenant_cnpj=data.get("tenantCnpj"),
            downloads=(
                EnvelopeVerificationDownloads.from_dict(data["downloads"])
                if data.get("downloads") is not None
                else None
            ),
            completed_at=data.get("completedAt"),
            signer_confidentiality=data.get("signerConfidentiality"),
        )
