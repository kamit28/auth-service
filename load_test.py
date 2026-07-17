import random
from locust import HttpUser, task, between, events

TEST_USERS = []

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """
    Executes once before the test starts.
    Pre-populates the DB with users via your registration endpoint.
    """
    print("Pre-registering load-testing user pool...")
    client = environment.runner.client
    
    for i in range(1, 101):
        email = f"loaduser_{i}@test.com"
        password = "aSecurePassword123!"
        
        response = client.post(
            "/api/v1/auth/register",
            json={"email": email, "password": password}
        )
        if response.status_code in:
            TEST_USERS.append({"email": email, "password": password})

class AuthServiceLoadTester(HttpUser):
    wait_time = between(0.1, 0.5)

    @task(1)
    def test_login_endpoint(self):
        """
        Repeatedly hits the login API to test async concurrency limits.
        """
        if not TEST_USERS:
            return

        user_credentials = random.choice(TEST_USERS)
        
        headers = {"Content-Type": "application/json"}
        payload = {
            "email": user_credentials["email"],
            "password": user_credentials["password"]
        }
        
        with self.client.post("/api/v1/auth/login", json=payload, headers=headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Unexpected status code: {response.status_code}")

    @task(2)
    def test_health_check(self):
        """
        Simulates infrastructure check polling (ALB/Kubernetes probes).
        """
        self.client.get("/healthz")
