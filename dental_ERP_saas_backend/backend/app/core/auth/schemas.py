"""Pydantic schemas for authentication."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserRegister(BaseModel):
    """Schema for user registration."""

    clinic_name: str = Field(min_length=1, max_length=200)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: str = Field(min_length=1, max_length=20)
    clinic_address: str | None = Field(default=None, max_length=1000)
    preferred_plan: str = Field(min_length=1, max_length=20)
    marketing_source: str | None = Field(default=None, max_length=100)
    password: str = Field(min_length=8)
    accept_terms: bool

    @field_validator("preferred_plan")
    @classmethod
    def validate_preferred_plan(cls, value: str) -> str:
        valid_plans = {"starter", "professional", "enterprise"}
        normalized = value.strip().lower()
        if normalized not in valid_plans:
            raise ValueError(
                f"Invalid preferred_plan '{value}'. Must be one of: {', '.join(sorted(valid_plans))}"
            )
        return normalized

    @field_validator("accept_terms")
    @classmethod
    def validate_accept_terms(cls, value: bool) -> bool:
        if not value:
            raise ValueError("Terms and privacy policy must be accepted")
        return value


class UserLogin(BaseModel):
    """Schema for user login."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Schema for token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    """Schema for token refresh request."""

    refresh_token: str


class UserResponse(BaseModel):
    """Schema for user response."""

    id: UUID
    email: str
    first_name: str
    last_name: str
    professional_id: str | None = None
    global_role: str | None = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ClinicResponse(BaseModel):
    """Schema for clinic response."""

    id: UUID
    name: str
    role: str  # User's role in this clinic

    model_config = ConfigDict(from_attributes=True)


class PlatformClinicResponse(BaseModel):
    """Schema for platform admin clinic listing."""

    id: UUID
    name: str
    subdomain: str | None = None
    custom_domain: str | None = None
    plan_type: str
    status: str
    signup_date: datetime | None = None
    expiry_date: datetime | None = None
    marketing_source: str | None = None
    accepted_terms: bool = False
    usage_limits: dict = Field(default_factory=dict)

    model_config = ConfigDict(from_attributes=True)


class PlatformUserResponse(BaseModel):
    """Schema for platform admin user listing."""

    id: UUID
    email: str
    first_name: str
    last_name: str
    global_role: str | None = None
    is_active: bool
    clinics: list[ClinicResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


# --- Clinic metadata admin (moved from clinical module in B.5) ---------


class ClinicAddressUpdate(BaseModel):
    """Schema for address fields on a clinic."""

    street: str | None = Field(default=None, max_length=200)
    city: str | None = Field(default=None, max_length=100)
    postal_code: str | None = Field(default=None, max_length=20)
    country: str | None = Field(default=None, max_length=100)


class ClinicMetadataUpdate(BaseModel):
    """Schema for updating clinic info (admin only)."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    tax_id: str | None = Field(default=None, max_length=20)
    legal_name: str | None = Field(default=None, max_length=200)
    address: ClinicAddressUpdate | None = None
    phone: str | None = Field(default=None, max_length=20)
    email: EmailStr | None = None
    subdomain: str | None = Field(default=None, max_length=100)
    custom_domain: str | None = Field(default=None, max_length=255)
    status: str | None = Field(default=None, max_length=20)
    plan_type: str | None = Field(default=None, max_length=20)
    expiry_date: datetime | None = None
    timezone: str | None = Field(default=None, max_length=64)
    currency: str | None = Field(default=None, pattern="^[A-Z]{3}$")

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str | None) -> str | None:
        if value is None:
            return value
        from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(
                f"Invalid timezone '{value}'. Must be an IANA id "
                "(e.g. 'Europe/Madrid', 'America/New_York')."
            ) from exc
        return value


class PlatformClinicUpdate(BaseModel):
    """Schema for platform admin clinic approval and updates."""

    status: str | None = Field(default=None, max_length=20)
    plan_type: str | None = Field(default=None, max_length=20)
    subdomain: str | None = Field(default=None, max_length=100)
    expiry_date: datetime | None = None


class _ClinicCabinetBrief(BaseModel):
    """Minimal cabinet projection for the clinic metadata endpoint.

    Agenda owns the full cabinet schema; this is a core-layer view so
    core doesn't need to import from modules.
    """

    id: UUID
    name: str
    color: str
    display_order: int = 0
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)


class ClinicMetadataResponse(BaseModel):
    """Schema for clinic metadata detail response."""

    id: UUID
    name: str
    tax_id: str
    legal_name: str | None = None
    address: dict | None
    phone: str | None
    email: str | None
    subdomain: str | None = None
    custom_domain: str | None = None
    status: str
    plan_type: str
    signup_date: datetime | None = None
    expiry_date: datetime | None = None
    marketing_source: str | None = None
    accepted_terms: bool = False
    usage_limits: dict
    billing_info: dict
    timezone: str
    currency: str
    settings: dict
    cabinets: list[_ClinicCabinetBrief]

    model_config = ConfigDict(from_attributes=True)


class MeResponse(BaseModel):
    """Schema for /me endpoint response."""

    user: UserResponse
    clinics: list[ClinicResponse]
    permissions: list[str]


class AuthResponse(BaseModel):
    """Schema for auth response with user info (login/refresh)."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse
    clinics: list[ClinicResponse]


class SignupResponse(BaseModel):
    """Schema for signup request responses."""

    clinic_id: UUID
    status: str


class UserCreate(BaseModel):
    """Schema for admin creating a new user."""

    email: EmailStr
    password: str = Field(min_length=8)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    role: str = Field(
        description="Clinic-level role: platform_admin, admin, dentist, hygienist, assistant, receptionist"
    )
    clinic_id: UUID | None = Field(
        default=None, description="Clinic ID. If not provided, uses admin's current clinic"
    )
    global_role: str | None = Field(
        default=None, description="Global role for platform-level users: platform_admin"
    )


class UserWithRoleResponse(BaseModel):
    """Schema for user with their clinic role."""

    id: UUID
    email: str
    first_name: str
    last_name: str
    is_active: bool
    role: str
    global_role: str | None = None
    created_at: str

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    """Schema for updating a user."""

    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    role: str | None = Field(
        default=None,
        description="Clinic-level role: platform_admin, admin, dentist, hygienist, assistant, receptionist",
    )
    global_role: str | None = Field(
        default=None, description="Global role for platform-level users: platform_admin"
    )
    is_active: bool | None = None


class ProfessionalResponse(BaseModel):
    """Schema for professional response (dentists and hygienists)."""

    id: UUID
    email: str
    first_name: str
    last_name: str
    role: str

    model_config = ConfigDict(from_attributes=True)
