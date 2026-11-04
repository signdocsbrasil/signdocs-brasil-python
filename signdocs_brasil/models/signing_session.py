"""Signing session data models."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from .transaction import OtpChannel


@dataclass
class SignerRequest:
    """Signer information for session creation."""

    name: str
    user_external_id: str
    email: str | None = None
    phone: str | None = None
    cpf: str | None = None
    cnpj: str | None = None
    otp_channel: OtpChannel | None = None
    otp_channel_selectable: bool | None = None
    birth_date: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SignerRequest:
        return cls(
            name=data["name"],
            user_external_id=data["userExternalId"],
            email=data.get("email"),
            phone=data.get("phone"),
            cpf=data.get("cpf"),
            cnpj=data.get("cnpj"),
            otp_channel=data.get("otpChannel"),
            otp_channel_selectable=data.get("otpChannelSelectable"),
            birth_date=data.get("birthDate"),
        )

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"name": self.name, "userExternalId": self.user_external_id}
        if self.email is not None:
            d["email"] = self.email
        if self.phone is not None:
            d["phone"] = self.phone
        if self.cpf is not None:
            d["cpf"] = self.cpf
        if self.cnpj is not None:
            d["cnpj"] = self.cnpj
        if self.otp_channel is not None:
            d["otpChannel"] = self.otp_channel
        if self.otp_channel_selectable is not None:
            d["otpChannelSelectable"] = self.otp_channel_selectable
        if self.birth_date is not None:
            d["birthDate"] = self.birth_date
        return d


@dataclass
class PolicyRequest:
    """Policy configuration for session creation."""

    profile: str
    custom_steps: list[str] | None = None
    #: Minimum facial-match similarity required (BIOMETRIC_MATCH,
    #: DOCUMENT_PHOTO_MATCH). Tightens only — a value below the tenant's
    #: configured threshold is rejected with 400 naming the current minimum,
    #: never silently ignored. Percentage (95) or fraction (0.95).
    min_similarity: float | None = None
    #: Minimum liveness confidence required (BIOMETRIC_LIVENESS). Same rule:
    #: tightens only, 400 when below the tenant's floor.
    min_liveness_confidence: float | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"profile": self.profile}
        if self.custom_steps is not None:
            d["customSteps"] = self.custom_steps
        if self.min_similarity is not None:
            d["minSimilarity"] = self.min_similarity
        if self.min_liveness_confidence is not None:
            d["minLivenessConfidence"] = self.min_liveness_confidence
        return d


@dataclass
class DocumentRequest:
    """Inline document for session creation."""

    content: str
    filename: str | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"content": self.content}
        if self.filename is not None:
            d["filename"] = self.filename
        return d


@dataclass
class ActionRequest:
    """Action metadata for ACTION_AUTHENTICATION sessions."""

    type: str
    description: str
    reference: str | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"type": self.type, "description": self.description}
        if self.reference is not None:
            d["reference"] = self.reference
        return d


@dataclass
class AppearanceRequest:
    """Appearance configuration for the signing UI."""

    brand_color: str | None = None
    logo_url: str | None = None
    company_name: str | None = None
    background_color: str | None = None
    text_color: str | None = None
    button_text_color: str | None = None
    border_radius: str | None = None
    header_style: Literal["full", "minimal", "none"] | None = None
    font_family: str | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {}
        if self.brand_color is not None:
            d["brandColor"] = self.brand_color
        if self.logo_url is not None:
            d["logoUrl"] = self.logo_url
        if self.company_name is not None:
            d["companyName"] = self.company_name
        if self.background_color is not None:
            d["backgroundColor"] = self.background_color
        if self.text_color is not None:
            d["textColor"] = self.text_color
        if self.button_text_color is not None:
            d["buttonTextColor"] = self.button_text_color
        if self.border_radius is not None:
            d["borderRadius"] = self.border_radius
        if self.header_style is not None:
            d["headerStyle"] = self.header_style
        if self.font_family is not None:
            d["fontFamily"] = self.font_family
        return d


@dataclass
class ReferenceImageRequest:
    """Reference image for biometric matching."""

    content: str  # base64-encoded JPEG

    def to_dict(self) -> dict[str, Any]:
        return {"content": self.content}


@dataclass
class Owner:
    """Identity of the requester creating a signing session or envelope,
    distinct from the signer. When provided, SignDocs automatically:

    1. Emails each signer an invitation with their signing URL — when
       ``signer.email`` differs from ``owner.email`` (case-insensitive).
    2. Emails the owner a completion notification per signer completion
       (and a final "all signed" message for envelopes).

    Omit to keep the traditional behavior: the caller delivers signing
    URLs via their own channels and uses webhooks for completion state.
    """

    email: str | None = None
    name: str | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {}
        if self.email is not None:
            d["email"] = self.email
        if self.name is not None:
            d["name"] = self.name
        return d


@dataclass
class CreateSigningSessionRequest:
    """Request to create a new signing session."""

    purpose: Literal["DOCUMENT_SIGNATURE", "ACTION_AUTHENTICATION"]
    policy: PolicyRequest
    signer: SignerRequest
    document: DocumentRequest | None = None
    action: ActionRequest | None = None
    return_url: str | None = None
    cancel_url: str | None = None
    metadata: dict[str, str] | None = None
    locale: Literal["pt-BR", "en", "es"] | None = None
    expires_in_minutes: int | None = None
    appearance: AppearanceRequest | None = None
    reference_image: ReferenceImageRequest | None = None
    owner: Owner | None = None
    #: Channels SignDocs uses to deliver the signing link to this signer.
    #: ``None`` keeps the previous behavior: the invite email only, under the
    #: ``owner`` rule. WhatsApp and Telegram are enabled on request;
    #: ``"whatsapp"`` requires ``signer.phone`` in E.164 and ``"telegram"``
    #: requires ``signer.cpf``. Each WhatsApp or Telegram send consumes the
    #: tenant's message quota (429 once it runs out).
    deliver_via: list[Literal["email", "whatsapp", "telegram"]] | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "purpose": self.purpose,
            "policy": self.policy.to_dict(),
            "signer": self.signer.to_dict(),
        }
        if self.document is not None:
            d["document"] = self.document.to_dict()
        if self.action is not None:
            d["action"] = self.action.to_dict()
        if self.return_url is not None:
            d["returnUrl"] = self.return_url
        if self.cancel_url is not None:
            d["cancelUrl"] = self.cancel_url
        if self.metadata is not None:
            d["metadata"] = self.metadata
        if self.locale is not None:
            d["locale"] = self.locale
        if self.expires_in_minutes is not None:
            d["expiresInMinutes"] = self.expires_in_minutes
        if self.appearance is not None:
            d["appearance"] = self.appearance.to_dict()
        if self.reference_image is not None:
            d["referenceImage"] = self.reference_image.to_dict()
        if self.owner is not None:
            owner_dict = self.owner.to_dict()
            if owner_dict:
                d["owner"] = owner_dict
        if self.deliver_via is not None:
            d["deliverVia"] = self.deliver_via
        return d


@dataclass
class SigningSession:
    """A signing session returned from the API."""

    session_id: str
    transaction_id: str
    status: str
    url: str
    client_secret: str
    expires_at: str
    created_at: str
    invite_sent: bool | None = None
    #: ``True`` when Meta accepted the WhatsApp message carrying the link —
    #: accepted, not delivered. ``None`` otherwise.
    whatsapp_invite_sent: bool | None = None
    #: Result of the Telegram delivery, set whenever ``deliver_via`` included
    #: ``"telegram"``. ``False`` means the link did not reach the signer over
    #: Telegram (no CPF registered with the bot, or the send failed).
    telegram_invite_sent: bool | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SigningSession:
        return cls(
            session_id=data["sessionId"],
            transaction_id=data["transactionId"],
            status=data["status"],
            url=data["url"],
            client_secret=data["clientSecret"],
            expires_at=data["expiresAt"],
            created_at=data["createdAt"],
            invite_sent=data.get("inviteSent"),
            whatsapp_invite_sent=data.get("whatsappInviteSent"),
            telegram_invite_sent=data.get("telegramInviteSent"),
        )


@dataclass
class SigningSessionStatus:
    """Lightweight session status for polling."""

    session_id: str
    transaction_id: str
    status: str
    completed_at: str | None = None
    evidence_id: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SigningSessionStatus:
        return cls(
            session_id=data["sessionId"],
            transaction_id=data["transactionId"],
            status=data["status"],
            completed_at=data.get("completedAt"),
            evidence_id=data.get("evidenceId"),
        )


@dataclass
class CancelSigningSessionResponse:
    """Response after cancelling a signing session."""

    session_id: str
    transaction_id: str
    status: str
    cancelled_at: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CancelSigningSessionResponse:
        return cls(
            session_id=data["sessionId"],
            transaction_id=data["transactionId"],
            status=data["status"],
            cancelled_at=data["cancelledAt"],
        )


@dataclass
class MintSigningLinkResponse:
    """A freshly minted signing URL for an existing session."""

    session_id: str
    transaction_id: str
    #: Single-use signing URL. Treat it as a bearer credential.
    url: str
    #: Deadline of the original session — this call does not extend it.
    expires_at: str
    #: Seconds remaining until ``expires_at``.
    expires_in: int

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MintSigningLinkResponse:
        return cls(
            session_id=data["sessionId"],
            transaction_id=data["transactionId"],
            url=data["url"],
            expires_at=data["expiresAt"],
            expires_in=data["expiresIn"],
        )


@dataclass
class SigningSessionListItem:
    """A session in a list response."""

    session_id: str
    transaction_id: str
    status: str
    created_at: str
    expires_at: str
    locale: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SigningSessionListItem:
        return cls(
            session_id=data["sessionId"],
            transaction_id=data["transactionId"],
            status=data["status"],
            created_at=data["createdAt"],
            expires_at=data["expiresAt"],
            locale=data.get("locale", "pt-BR"),
        )


@dataclass
class ListSigningSessionsResponse:
    """Response from list signing sessions."""

    sessions: list[SigningSessionListItem]
    next_cursor: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ListSigningSessionsResponse:
        return cls(
            sessions=[SigningSessionListItem.from_dict(s) for s in data.get("sessions", [])],
            next_cursor=data.get("nextCursor"),
        )


@dataclass
class ListSigningSessionsParams:
    """Parameters for listing signing sessions."""

    status: str = "ACTIVE"
    limit: int = 20
    cursor: str | None = None


@dataclass
class Geolocation:
    """Geographic coordinates captured during a signing step."""

    latitude: float | None = None
    longitude: float | None = None
    accuracy: float | None = None
    source: Literal["GPS", "IP", "WIFI", "CELL"] | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {}
        if self.latitude is not None:
            d["latitude"] = self.latitude
        if self.longitude is not None:
            d["longitude"] = self.longitude
        if self.accuracy is not None:
            d["accuracy"] = self.accuracy
        if self.source is not None:
            d["source"] = self.source
        return d


@dataclass
class DeviceInfo:
    """Device characteristics recorded in the evidence alongside geolocation."""

    screen_width: int | None = None
    screen_height: int | None = None
    language: str | None = None
    platform: str | None = None
    touch_points: int | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {}
        if self.screen_width is not None:
            d["screenWidth"] = self.screen_width
        if self.screen_height is not None:
            d["screenHeight"] = self.screen_height
        if self.language is not None:
            d["language"] = self.language
        if self.platform is not None:
            d["platform"] = self.platform
        if self.touch_points is not None:
            d["touchPoints"] = self.touch_points
        return d


@dataclass
class AdvanceSessionRequest:
    """Request to advance a signing session step."""

    action: Literal[
        "confirm_signer",
        "accept",
        "verify_otp",
        "resend_otp",
        "start_liveness",
        "complete_liveness",
        "prepare_signing",
        "complete_signing",
        "complete_document_photo",
    ]
    #: CPF or CNPJ the signer types to confirm their identity
    #: (``confirm_signer``).
    cpf_cnpj: str | None = None
    otp_code: str | None = None
    otp_channel: OtpChannel | None = None
    liveness_session_id: str | None = None
    certificate_chain_pems: list[str] | None = None
    signature_request_id: str | None = None
    raw_signature_base64: str | None = None
    #: Base64 identity-document photo, max 5MB (``complete_document_photo``).
    document_image: str | None = None
    document_type: str | None = None
    #: Sandbox-only simulated scores, so a rejection can be rehearsed. Read
    #: only once the step already resolved to sandbox — they can never make a
    #: real verification pass.
    sandbox_similarity: float | None = None
    sandbox_liveness_confidence: float | None = None
    sandbox_brightness: float | None = None
    sandbox_sharpness: float | None = None
    geolocation: Geolocation | None = None
    device_info: DeviceInfo | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"action": self.action}
        if self.otp_code is not None:
            d["otpCode"] = self.otp_code
        if self.otp_channel is not None:
            d["otpChannel"] = self.otp_channel
        if self.liveness_session_id is not None:
            d["livenessSessionId"] = self.liveness_session_id
        if self.certificate_chain_pems is not None:
            d["certificateChainPems"] = self.certificate_chain_pems
        if self.signature_request_id is not None:
            d["signatureRequestId"] = self.signature_request_id
        if self.raw_signature_base64 is not None:
            d["rawSignatureBase64"] = self.raw_signature_base64
        if self.cpf_cnpj is not None:
            d["cpfCnpj"] = self.cpf_cnpj
        if self.document_image is not None:
            d["documentImage"] = self.document_image
        if self.document_type is not None:
            d["documentType"] = self.document_type
        if self.sandbox_similarity is not None:
            d["sandboxSimilarity"] = self.sandbox_similarity
        if self.sandbox_liveness_confidence is not None:
            d["sandboxLivenessConfidence"] = self.sandbox_liveness_confidence
        if self.sandbox_brightness is not None:
            d["sandboxBrightness"] = self.sandbox_brightness
        if self.sandbox_sharpness is not None:
            d["sandboxSharpness"] = self.sandbox_sharpness
        if self.geolocation is not None:
            d["geolocation"] = self.geolocation.to_dict()
        if self.device_info is not None:
            d["deviceInfo"] = self.device_info.to_dict()
        return d


@dataclass
class ResendSigningInviteRequest:
    """Request to resend a session's invite, optionally on chosen channels."""

    #: Channels for this resend. ``None``: the channels the signer was created
    #: with, or e-mail for sessions with none recorded.
    deliver_via: list[Literal["email", "whatsapp", "telegram"]] | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {}
        if self.deliver_via is not None:
            d["deliverVia"] = self.deliver_via
        return d


@dataclass
class ResendSigningInviteResponse:
    """Result of resending a session's invite."""

    session_id: str
    transaction_id: str
    #: When the invite was resent (ISO 8601 UTC).
    resent_at: str
    #: E-mail the invite was resent to. Set only when the resend included e-mail.
    to: str | None = None
    #: ``True`` when Meta accepted the WhatsApp message, which does not confirm
    #: delivery. ``None`` otherwise.
    whatsapp_invite_sent: bool | None = None
    #: Result of the Telegram send, set whenever the resend included Telegram.
    #: ``False`` means the invite did not arrive.
    telegram_invite_sent: bool | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ResendSigningInviteResponse:
        return cls(
            session_id=data["sessionId"],
            transaction_id=data["transactionId"],
            resent_at=data["resentAt"],
            to=data.get("to"),
            whatsapp_invite_sent=data.get("whatsappInviteSent"),
            telegram_invite_sent=data.get("telegramInviteSent"),
        )


@dataclass
class ResendOtpRequest:
    """Request to resend the OTP challenge, optionally on a chosen channel."""

    channel: OtpChannel | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {}
        if self.channel is not None:
            d["channel"] = self.channel
        return d


@dataclass
class AdvanceSessionStep:
    """A step within an advance session response."""

    step_id: str
    type: str
    status: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AdvanceSessionStep:
        return cls(
            step_id=data["stepId"],
            type=data["type"],
            status=data.get("status"),
        )


@dataclass
class SandboxData:
    """Sandbox-only data returned in HML environment."""

    otp_code: str | None = None
    #: The biometric step will auto-approve.
    auto_pass: bool | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SandboxData:
        return cls(otp_code=data.get("otpCode"), auto_pass=data.get("autoPass"))


@dataclass
class AdvanceFallback:
    """Set when the policy diverted to an alternative step instead of failing."""

    triggered: bool
    reason: str
    next_step_type: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AdvanceFallback:
        return cls(
            triggered=bool(data.get("triggered")),
            reason=data.get("reason", ""),
            next_step_type=data.get("nextStepType"),
        )


@dataclass
class AdvanceSessionResponse:
    """Response after advancing a signing session step."""

    session_id: str
    status: str
    current_step: AdvanceSessionStep | None = None
    next_step: AdvanceSessionStep | None = None
    evidence_id: str | None = None
    redirect_url: str | None = None
    completed_at: str | None = None
    hosted_url: str | None = None
    liveness_session_id: str | None = None
    signature_request_id: str | None = None
    hash_to_sign: str | None = None
    hash_algorithm: str | None = None
    signature_algorithm: str | None = None
    sandbox: SandboxData | None = None
    #: Why a step was rejected, when the step fails but the *request* does not.
    #:
    #: This is the part that matters most in a biometric integration: a
    #: rejected step comes back **200** with the session still ``ACTIVE`` and
    #: the reason here, not as an HTTP error. Code that only branches on the
    #: HTTP status reads a rejection as success.
    #:
    #: Emitted today: ``BIOMETRIC_MATCH_FAILED``, ``LIVENESS_NOT_COMPLETED``,
    #: ``DOCUMENT_QUALITY_LOW``, ``DOCUMENT_MATCH_FAILED`` and the
    #: ``SERPRO_*`` family.
    error_code: str | None = None
    #: pt-BR text addressed to the signer, ready to display.
    error_detail: str | None = None
    #: True while the step has attempts left. Once they run out the step goes
    #: FAILED and this is false — the signal that retrying will not help.
    retryable: bool | None = None
    fallback: AdvanceFallback | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AdvanceSessionResponse:
        current_step = None
        if data.get("currentStep") is not None:
            current_step = AdvanceSessionStep.from_dict(data["currentStep"])
        next_step = None
        if data.get("nextStep") is not None:
            next_step = AdvanceSessionStep.from_dict(data["nextStep"])
        sandbox = None
        if data.get("sandbox") is not None:
            sandbox = SandboxData.from_dict(data["sandbox"])
        fallback = None
        if data.get("fallback") is not None:
            fallback = AdvanceFallback.from_dict(data["fallback"])
        return cls(
            session_id=data["sessionId"],
            status=data["status"],
            current_step=current_step,
            next_step=next_step,
            evidence_id=data.get("evidenceId"),
            redirect_url=data.get("redirectUrl"),
            completed_at=data.get("completedAt"),
            hosted_url=data.get("hostedUrl"),
            liveness_session_id=data.get("livenessSessionId"),
            signature_request_id=data.get("signatureRequestId"),
            hash_to_sign=data.get("hashToSign"),
            hash_algorithm=data.get("hashAlgorithm"),
            signature_algorithm=data.get("signatureAlgorithm"),
            sandbox=sandbox,
            error_code=data.get("errorCode"),
            error_detail=data.get("errorDetail"),
            retryable=data.get("retryable"),
            fallback=fallback,
        )


@dataclass
class BootstrapSigner:
    """Masked signer info in a session bootstrap response."""

    name: str
    masked_email: str | None = None
    masked_cpf: str | None = None
    otp_channel_selectable: bool | None = None
    available_otp_channels: list[OtpChannel] | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BootstrapSigner:
        return cls(
            name=data["name"],
            masked_email=data.get("maskedEmail"),
            masked_cpf=data.get("maskedCpf"),
            otp_channel_selectable=data.get("otpChannelSelectable"),
            available_otp_channels=data.get("availableOtpChannels"),
        )


@dataclass
class BootstrapStep:
    """A step in a session bootstrap response."""

    step_id: str
    type: str
    status: str
    order: int

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BootstrapStep:
        return cls(
            step_id=data["stepId"],
            type=data["type"],
            status=data["status"],
            order=data["order"],
        )


@dataclass
class BootstrapDocument:
    """Document info in a session bootstrap response."""

    presigned_url: str | None = None
    filename: str | None = None
    hash: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BootstrapDocument:
        return cls(
            presigned_url=data.get("presignedUrl"),
            filename=data.get("filename"),
            hash=data.get("hash"),
        )


@dataclass
class ActionMetadata:
    """Action metadata in a session bootstrap response."""

    type: str
    description: str
    reference: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ActionMetadata:
        return cls(
            type=data["type"],
            description=data["description"],
            reference=data.get("reference"),
        )


@dataclass
class Appearance:
    """Appearance settings in a session bootstrap response."""

    brand_color: str | None = None
    logo_url: str | None = None
    company_name: str | None = None
    background_color: str | None = None
    text_color: str | None = None
    button_text_color: str | None = None
    border_radius: str | None = None
    header_style: str | None = None
    font_family: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Appearance:
        return cls(
            brand_color=data.get("brandColor"),
            logo_url=data.get("logoUrl"),
            company_name=data.get("companyName"),
            background_color=data.get("backgroundColor"),
            text_color=data.get("textColor"),
            button_text_color=data.get("buttonTextColor"),
            border_radius=data.get("borderRadius"),
            header_style=data.get("headerStyle"),
            font_family=data.get("fontFamily"),
        )


@dataclass
class SigningSessionBootstrap:
    """Full session bootstrap data returned by GET /v1/signing-sessions/{sessionId}."""

    session_id: str
    transaction_id: str
    status: str
    purpose: str
    signer: BootstrapSigner
    steps: list[BootstrapStep]
    locale: str
    expires_at: str
    document: BootstrapDocument | None = None
    action: ActionMetadata | None = None
    appearance: Appearance | None = None
    return_url: str | None = None
    cancel_url: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SigningSessionBootstrap:
        document = None
        if data.get("document") is not None:
            document = BootstrapDocument.from_dict(data["document"])
        action = None
        if data.get("action") is not None:
            action = ActionMetadata.from_dict(data["action"])
        appearance = None
        if data.get("appearance") is not None:
            appearance = Appearance.from_dict(data["appearance"])
        return cls(
            session_id=data["sessionId"],
            transaction_id=data["transactionId"],
            status=data["status"],
            purpose=data["purpose"],
            signer=BootstrapSigner.from_dict(data["signer"]),
            steps=[BootstrapStep.from_dict(s) for s in data.get("steps", [])],
            locale=data["locale"],
            expires_at=data["expiresAt"],
            document=document,
            action=action,
            appearance=appearance,
            return_url=data.get("returnUrl"),
            cancel_url=data.get("cancelUrl"),
        )
