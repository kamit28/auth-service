import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException
from app.domain.auth.service import AuthService
from app.domain.auth.schemas import UserRegister, UserLogin

@pytest.mark.asyncio
async def test_register_user_success():
    # Arrange
    mock_repo = MagicMock()
    mock_repo.get_user_by_email = AsyncMock(return_value=None)
    mock_repo.create_user = AsyncMock()
    
    service = AuthService(repository=mock_repo)
    payload = UserRegister(email="test@example.com", password="securepassword123")

    # Act
    response = await service.register_user(payload)

    # Assert
    assert response["message"] == "User registered successfully"
    mock_repo.get_user_by_email.assert_called_once_with("test@example.com")
    mock_repo.create_user.assert_called_once()

@pytest.mark.asyncio
async def test_register_user_already_exists():
    # Arrange
    mock_repo = MagicMock()
    mock_repo.get_user_by_email = AsyncMock(return_value={"id": 1, "email": "exists@example.com"})
    
    service = AuthService(repository=mock_repo)
    payload = UserRegister(email="exists@example.com", password="password123")

    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        await service.register_user(payload)
    
    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Email already registered"
