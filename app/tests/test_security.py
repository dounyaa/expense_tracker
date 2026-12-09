from app.security import hash_password, verify_password

def test_hash_password() -> None:
    password = "TestPassword123!"
    hashed = hash_password(password)

    assert hashed != password

def test_verify_correct_password() -> None:
    password = "TestPassword123!"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True

def test_verify_wrong_password() -> None:
    password = "TestPassword123!"
    hashed = hash_password(password)

    assert verify_password("WrongPassword", hashed) is False

def test_password_hash_uses_random_salt() -> None:
    password = "TestPassword123!"

    assert hash_password(password) != hash_password(password)