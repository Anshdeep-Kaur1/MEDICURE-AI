import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
FoodInstruction = Literal["any", "before_food", "after_food", "with_food", "empty_stomach"]


def _email(v: str) -> str:
    v = v.strip().lower()
    if not EMAIL_RE.match(v) or len(v) > 255:
        raise ValueError("Enter a valid email address.")
    return v


def _time(v: str | None) -> str | None:
    if v in (None, ""):
        return None
    if not TIME_RE.match(v):
        raise ValueError("Time must be in 24-hour HH:MM format, e.g. 08:00 or 21:30.")
    return v


def _name(v: str) -> str:
    v = v.strip()
    if len(v) < 3:
        raise ValueError("Name must contain at least 3 characters.")
    if not re.fullmatch(r"[A-Za-z\s]+", v):
        raise ValueError("Name should contain only letters.")
    return re.sub(r"\s+", " ", v)


def _phone(v: str) -> str:
    if not re.fullmatch(r"[6-9]\d{9}", v.strip()):
        raise ValueError("Enter a valid 10-digit Indian mobile number.")
    return v.strip()


def _strong_password(v: str) -> str:
    if len(v) < 8:
        raise ValueError("Password must contain at least 8 characters.")
    if not re.search(r"[A-Z]", v):
        raise ValueError("Password must contain at least one uppercase letter.")
    if not re.search(r"[a-z]", v):
        raise ValueError("Password must contain at least one lowercase letter.")
    if not re.search(r"[0-9]", v):
        raise ValueError("Password must contain at least one number.")
    if not re.search(r"[!@#$%^&*]", v):
        raise ValueError("Password must contain at least one special character (!@#$%^&*).")
    if len(v) > 128:
        raise ValueError("Password is too long.")
    return v


# ------------------------------------------------------------------ auth
class SignupIn(BaseModel):
    name: str
    email: str
    phone: str
    password: str
    confirm_password: str
    terms: bool

    @field_validator("name")
    @classmethod
    def v_name(cls, v):
        return _name(v)

    @field_validator("email")
    @classmethod
    def v_email(cls, v):
        return _email(v)

    @field_validator("phone")
    @classmethod
    def v_phone(cls, v):
        return _phone(v)

    @field_validator("password")
    @classmethod
    def v_password(cls, v):
        return _strong_password(v)

    @field_validator("terms")
    @classmethod
    def v_terms(cls, v):
        if not v:
            raise ValueError("You must agree to the terms and privacy policy.")
        return v

    @model_validator(mode="after")
    def v_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class LoginIn(BaseModel):
    email: str
    password: str = Field(min_length=1, max_length=128)
    remember_me: bool = False

    @field_validator("email")
    @classmethod
    def v_email(cls, v):
        return _email(v)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    first_name: str
    initials: str
    email: str
    phone: str
    created_at: datetime


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut


class ProfileUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None

    @field_validator("name")
    @classmethod
    def v_name(cls, v):
        return None if v is None else _name(v)

    @field_validator("phone")
    @classmethod
    def v_phone(cls, v):
        return None if v is None else _phone(v)


class ChangePasswordIn(BaseModel):
    current_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def v_new(cls, v):
        return _strong_password(v)


class ForgotPasswordIn(BaseModel):
    email: str

    @field_validator("email")
    @classmethod
    def v_email(cls, v):
        return _email(v)


class ResetPasswordIn(BaseModel):
    token: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def v_new(cls, v):
        return _strong_password(v)


# ------------------------------------------------------------------ medicines
class MedicineIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    ingredient: str | None = Field(default=None, max_length=200)
    dose: str | None = Field(default=None, max_length=50)
    time: str | None = None
    food_instruction: FoodInstruction = "any"
    notes: str | None = Field(default=None, max_length=1000)
    create_reminder: bool = True

    @field_validator("name")
    @classmethod
    def v_name(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("Medicine name is required.")
        return v

    @field_validator("time")
    @classmethod
    def v_time(cls, v):
        return _time(v)


class MedicineUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    ingredient: str | None = Field(default=None, max_length=200)
    dose: str | None = Field(default=None, max_length=50)
    time: str | None = None
    food_instruction: FoodInstruction | None = None
    notes: str | None = Field(default=None, max_length=1000)
    status: Literal["Active", "Stopped"] | None = None

    @field_validator("time")
    @classmethod
    def v_time(cls, v):
        return _time(v)


class SimulateIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    ingredient: str | None = Field(default=None, max_length=200)
    dose: str | None = Field(default=None, max_length=50)
    time: str | None = None
    food_instruction: FoodInstruction = "any"

    @field_validator("time")
    @classmethod
    def v_time(cls, v):
        return _time(v)


# ------------------------------------------------------------------ reminders / history / scanner / assistant
class ReminderIn(BaseModel):
    medicine_id: int
    time: str

    @field_validator("time")
    @classmethod
    def v_time(cls, v):
        r = _time(v)
        if r is None:
            raise ValueError("Time is required.")
        return r


class SnapshotIn(BaseModel):
    label: str | None = Field(default=None, max_length=120)


class MatchTextIn(BaseModel):
    lines: list[str] = Field(min_length=1, max_length=100)


class ConfirmItem(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    ingredient: str | None = Field(default=None, max_length=200)
    dose: str | None = Field(default=None, max_length=50)
    time: str | None = None
    food_instruction: FoodInstruction = "any"

    @field_validator("time")
    @classmethod
    def v_time(cls, v):
        return _time(v)


class ConfirmIn(BaseModel):
    items: list[ConfirmItem] = Field(min_length=1, max_length=30)


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=1000)

    @field_validator("message")
    @classmethod
    def v_msg(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("Message cannot be empty.")
        return v
