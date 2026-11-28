"""Verification resource for verifying evidence and downloading artifacts."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..models.evidence import (
    EnvelopeVerificationResponse,
    VerificationDownloadsResponse,
    VerificationResponse,
    VerifyDocumentRequest,
    VerifyDocumentResponse,
)

if TYPE_CHECKING:
    from .._http_client import HttpClient


class VerificationResource:
    """Verification operations.

    Most methods (``verify``, ``downloads``, ``verify_envelope``) are public
    and require no authentication. ``verify_document`` is the exception: it is
    authenticated and requires production credentials with the
    ``verification:write`` scope.
    """

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def verify(
        self, evidence_id: str, *, timeout: int | None = None,
    ) -> VerificationResponse:
        """Verify an evidence record by its ID.

        This endpoint is public and does not require authentication.

        Args:
            evidence_id: The evidence identifier.
            timeout: Per-request timeout in milliseconds.

        Returns:
            VerificationResponse with validity status and signer info.
        """
        data = self._http.request(
            "GET",
            f"/v1/verify/{evidence_id}",
            no_auth=True,
            timeout=timeout,
        )
        return VerificationResponse.from_dict(data)

    def downloads(
        self, evidence_id: str, *, timeout: int | None = None,
    ) -> VerificationDownloadsResponse:
        """Get download URLs for evidence artifacts.

        This endpoint is public and does not require authentication.

        Args:
            evidence_id: The evidence identifier.
            timeout: Per-request timeout in milliseconds.

        Returns:
            VerificationDownloadsResponse with pre-signed download URLs.
        """
        data = self._http.request(
            "GET",
            f"/v1/verify/{evidence_id}/downloads",
            no_auth=True,
            timeout=timeout,
        )
        return VerificationDownloadsResponse.from_dict(data)

    def verify_envelope(
        self, envelope_id: str, *, timeout: int | None = None,
    ) -> EnvelopeVerificationResponse:
        """Verify a multi-signer envelope by its ID.

        Returns the envelope status, the list of signers (each with an
        ``evidence_id`` for drill-down via :meth:`verify`), and consolidated
        download URLs. For non-PDF envelopes signed with digital
        certificates, the consolidated ``.p7s`` containing every signer's
        ``SignerInfo`` is exposed via
        ``downloads.consolidated_signature``.

        This endpoint is public and does not require authentication.

        Args:
            envelope_id: The envelope identifier.
            timeout: Per-request timeout in milliseconds.

        Returns:
            EnvelopeVerificationResponse describing the envelope.
        """
        data = self._http.request(
            "GET",
            f"/v1/verify/envelope/{envelope_id}",
            no_auth=True,
            timeout=timeout,
        )
        return EnvelopeVerificationResponse.from_dict(data)

    def verify_document(
        self,
        request: VerifyDocumentRequest,
        *,
        idempotency_key: str | None = None,
        timeout: int | None = None,
    ) -> VerifyDocumentResponse:
        """Detect whether a PDF already carries signatures.

        Unlike the other verification methods, this endpoint is
        **authenticated**: it requires a Bearer token with the
        ``verification:write`` scope and runs only against
        **production credentials** (the SDK calls it regardless, but the
        API rejects non-production tenants).

        Set ``request.validate = True`` to also validate each signature
        against ICP-Brasil (integrity, chain, certificate validity at signing
        time, CRL revocation; ``check_revocation=False`` skips the CRL).
        Validation is contracted separately: tenants without it get 403, and
        it consumes the ``signatureValidations`` quota instead of
        ``verification``. A certificate that expired *after* signing still
        yields ``VALID``; only proven revocation, tampering or a non-ICP chain
        yield ``INVALID``; an unreachable CRL yields ``INDETERMINATE``. The
        response never contains signer identity.

        Args:
            request: The document to verify (base64-encoded PDF + optional
                filename, ``validate`` and ``check_revocation``).
            idempotency_key: Optional idempotency key; generated when omitted.
                The endpoint is metered and its answer is a pure function of
                the PDF, so an unkeyed retry pays the verification quota twice
                for an identical result.
            timeout: Per-request timeout in milliseconds.

        Returns:
            VerifyDocumentResponse describing whether the PDF is signed and
            the signatures detected, plus ``validation`` objects when
            ``validate=True``.
        """
        data = self._http.request_with_idempotency(
            "POST",
            "/v1/verify/document",
            body=request.to_dict(),
            idempotency_key=idempotency_key,
            timeout=timeout,
        )
        return VerifyDocumentResponse.from_dict(data)
