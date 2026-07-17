from fastapi import status

def test_registration_and_login_flow(client):
    # 1. Register a new user account profile securely
    register_payload = {
        "email": "integration_test@example.com",
        "password": "supersecretpassword"
    }
    reg_response = client.post("/api/v1/auth/register", json=register_payload)
    assert reg_response.status_code == status.HTTP_201_CREATED
    assert reg_response.json()["message"] == "User registered successfully"

    # 2. Login with the freshly built user credentials
    login_payload = {
        "email": "integration_test@example.com",
        "password": "supersecretpassword"
    }
    login_response = client.post("/api/v1/auth/login", json=login_payload)
    assert login_response.status_code == status.HTTP_200_OK
    
    token_data = login_response.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"

def test_login_with_invalid_credentials(client):
    # Try logging into an account that hasn't been created
    invalid_payload = {
        "email": "ghost@example.com",
        "password": "wrongpassword"
    }
    response = client.post("/api/v1/auth/login", json=invalid_payload)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Incorrect email or password"

def test_healthz_endpoint(client):
    # Simple, high-speed infra path test
    response = client.get("/healthz")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "healthy"}
