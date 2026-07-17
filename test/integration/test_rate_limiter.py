import pytest
from fastapi import status

def test_registration_rate_limiting_threshold(client):
    """
    Validates that the Registration Rate Limiting Policy triggers exactly on the 6th invocation.
    Policy Constraints: Max 5 requests per window slot.
    """
    for i in range(5):
        unique_payload = {
            "email": f"ratelimit_{i}@example.com",
            "password": "SecurePassword123!"
        }
        response = client.post("/api/v1/auth/register", json=unique_payload)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.status_code != status.HTTP_429_TOO_MANY_REQUESTS

    blocked_payload = {
        "email": "ratelimit_burst@example.com",
        "password": "SecurePassword123!"
    }
    blocked_response = client.post("/api/v1/auth/register", json=blocked_payload)
    
    assert blocked_response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    
    response_json = blocked_response.json()
    assert response_json["error"] == "Too Many Requests"
    assert "Registration Policy" in response_json["detail"]
    assert "Retry-After" in blocked_response.headers
