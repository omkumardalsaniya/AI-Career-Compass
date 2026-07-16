def test_register_user_success(client):
    payload = {
        "email": "teststudent@univ.edu",
        "password": "securepassword123",
        "full_name": "Test Student",
        "cgpa": 8.5
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == payload["email"]
    assert data["full_name"] == payload["full_name"]
    assert data["cgpa"] == payload["cgpa"]
    assert "id" in data
    assert data["role"] == "admin"  # The first registered user in db is made admin for convenience

def test_register_duplicate_email_fails(client):
    payload = {
        "email": "duplicate@univ.edu",
        "password": "password123",
        "full_name": "First User",
        "cgpa": 7.5
    }
    # Register first time
    res1 = client.post("/api/auth/register", json=payload)
    assert res1.status_code == 201
    
    # Register second time with duplicate email
    res2 = client.post("/api/auth/register", json=payload)
    assert res2.status_code == 400
    assert "already registered" in res2.json()["detail"]

def test_login_success_and_get_me(client):
    # 1. Register user
    payload = {
        "email": "user@univ.edu",
        "password": "mysecretpassword",
        "full_name": "Active Student"
    }
    client.post("/api/auth/register", json=payload)
    
    # 2. Login
    login_payload = {
        "email": payload["email"],
        "password": payload["password"]
    }
    login_response = client.post("/api/auth/login", json=login_payload)
    assert login_response.status_code == 200
    token_data = login_response.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    
    # 3. Request protected route (/api/auth/me) with token
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    me_response = client.get("/api/auth/me", headers=headers)
    assert me_response.status_code == 200
    me_data = me_response.json()
    assert me_data["email"] == payload["email"]
    assert me_data["full_name"] == payload["full_name"]

def test_login_invalid_password_fails(client):
    payload = {
        "email": "wrongpass@univ.edu",
        "password": "correctpassword",
        "full_name": "Student A"
    }
    client.post("/api/auth/register", json=payload)
    
    # Login with wrong password
    login_payload = {
        "email": payload["email"],
        "password": "wrongpassword"
    }
    response = client.post("/api/auth/login", json=login_payload)
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]
