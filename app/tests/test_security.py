from app.security import hash_password, verify_password, create_access_token, decode_access_token
import jwt
import pytest
from app.security import SECRET_KEY, JWT_ALGORITHM, JWT_EXPIRATION_MINUTES
from datetime import datetime, timedelta, timezone
from jwt.exceptions import ExpiredSignatureError, InvalidSignatureError, MissingRequiredClaimError

SECURITY_DATA = {
    "password": "TestPassword123!",
    "user_id": 42,
    "wrong_secret_key": "test-only-secret-key-not-for-production-123456",
}

def test_hash_password() -> None:
    password = SECURITY_DATA["password"]
    hashed = hash_password(password)

    assert hashed != password

def test_verify_correct_password() -> None:
    password = SECURITY_DATA["password"]
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True

def test_verify_wrong_password() -> None:
    password = SECURITY_DATA["password"]
    hashed = hash_password(password)

    assert verify_password("WrongPassword", hashed) is False

def test_password_hash_uses_random_salt() -> None:
    password = SECURITY_DATA["password"]

    assert hash_password(password) != hash_password(password)

def test_decode_valid_access_token() -> None:
    token = create_access_token(SECURITY_DATA["user_id"])

    assert decode_access_token(token) == SECURITY_DATA["user_id"]

def test_decode_expired_access_token() -> None:
    expired_token = jwt.encode({
            "sub": str(SECURITY_DATA["user_id"]),
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        }, SECRET_KEY, algorithm=JWT_ALGORITHM)
    
    with pytest.raises(ExpiredSignatureError):
        decode_access_token(expired_token)

def test_decode_token_with_invalid_signature() -> None:
    invalid_token = jwt.encode(
        {
            "sub": str(SECURITY_DATA["user_id"]),
            "exp": datetime.now(timezone.utc) + timedelta(
                minutes=JWT_EXPIRATION_MINUTES
            ),
        },
        SECURITY_DATA["wrong_secret_key"],
        algorithm=JWT_ALGORITHM,
    )

    with pytest.raises(InvalidSignatureError):
        decode_access_token(invalid_token)

def test_decode_token_without_expiration() -> None:
    token_without_exp = jwt.encode(
        {
            "sub": str(SECURITY_DATA["user_id"]),
        },
        SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    with pytest.raises(MissingRequiredClaimError):
        decode_access_token(token_without_exp)
