from __future__ import annotations

import hmac
from typing import Literal

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, model_validator

from .config import Settings
from .errors import LabError
from .service import LicenseLabService


class ChallengeRequest(BaseModel):
    purpose: Literal["enroll", "renew", "deactivate"]
    device_id: str | None = Field(default=None, min_length=1, max_length=80)

    @model_validator(mode="after")
    def validate_device_target(self):
        if self.purpose == "enroll" and self.device_id is not None:
            raise ValueError("enrollment challenges must not include device_id")
        if self.purpose != "enroll" and self.device_id is None:
            raise ValueError("renewal and deactivation challenges require device_id")
        return self


class EnrollRequest(BaseModel):
    activation_code: str = Field(min_length=16, max_length=256)
    public_key_b64: str = Field(min_length=40, max_length=100)
    challenge_id: str = Field(min_length=1, max_length=80)
    proof_b64: str = Field(min_length=80, max_length=100)
    label: str = Field(default="", max_length=80)


class DeviceProofRequest(BaseModel):
    device_id: str = Field(min_length=1, max_length=80)
    challenge_id: str = Field(min_length=1, max_length=80)
    proof_b64: str = Field(min_length=80, max_length=100)


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings.from_env()
    service = LicenseLabService(config)
    service.ensure_demo_account()

    app = FastAPI(
        title="ArmorLab LicenseLab",
        version="0.1.0",
        description="本地合成授权服务；仅用于 ArmorLab-X 自建实验靶场。",
    )
    app.state.license_lab = service

    @app.exception_handler(LabError)
    async def handle_lab_error(_request, error: LabError):
        return JSONResponse(
            status_code=error.status_code,
            content={"error": error.code, "detail": str(error)},
        )

    @app.get("/healthz")
    def health():
        return {"status": "ok", "service": "armorlab-licenselab"}

    @app.get("/v1/keys/current")
    def current_signing_key():
        return service.public_key_info()

    @app.post("/v1/challenges")
    def create_challenge(request: ChallengeRequest):
        return service.create_challenge(request.purpose, request.device_id)

    @app.post("/v1/devices/enroll")
    def enroll(request: EnrollRequest):
        return service.enroll_device(
            activation_code=request.activation_code,
            public_key_b64=request.public_key_b64,
            challenge_id=request.challenge_id,
            proof_b64=request.proof_b64,
            label=request.label,
        )

    @app.post("/v1/licenses/renew")
    def renew(request: DeviceProofRequest):
        return service.renew_device(
            device_id=request.device_id,
            challenge_id=request.challenge_id,
            proof_b64=request.proof_b64,
        )

    @app.post("/v1/devices/deactivate")
    def deactivate(request: DeviceProofRequest):
        return service.deactivate_device(
            device_id=request.device_id,
            challenge_id=request.challenge_id,
            proof_b64=request.proof_b64,
        )

    @app.post("/v1/admin/devices/{device_id}/revoke")
    def admin_revoke(
        device_id: str,
        x_lab_admin_key: str | None = Header(default=None, alias="X-Lab-Admin-Key"),
    ):
        expected = config.admin_key
        if not expected or not x_lab_admin_key or not hmac.compare_digest(
            expected, x_lab_admin_key
        ):
            raise HTTPException(status_code=404, detail="not found")
        return service.admin_revoke_device(device_id)

    return app
