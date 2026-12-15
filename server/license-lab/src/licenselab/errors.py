class LabError(Exception):
    status_code = 400
    code = "lab_error"

    def __init__(self, message: str):
        super().__init__(message)


class NotFound(LabError):
    status_code = 404
    code = "not_found"


class InvalidActivationCode(LabError):
    status_code = 401
    code = "invalid_activation_code"


class InvalidProof(LabError):
    status_code = 401
    code = "invalid_device_proof"


class ChallengeExpired(LabError):
    status_code = 409
    code = "challenge_expired"


class ChallengeUsed(LabError):
    status_code = 409
    code = "challenge_already_used"


class ChallengeMismatch(LabError):
    status_code = 400
    code = "challenge_mismatch"


class SeatLimitExceeded(LabError):
    status_code = 409
    code = "seat_limit_exceeded"


class DeviceAlreadyBound(LabError):
    status_code = 409
    code = "device_already_bound"


class DeviceInactive(LabError):
    status_code = 409
    code = "device_inactive"


class AccountInactive(LabError):
    status_code = 403
    code = "account_inactive"


class LicenseInactive(LabError):
    status_code = 409
    code = "license_inactive"
