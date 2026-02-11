# Role-Based Access Control (RBAC) Testing Guide

This guide demonstrates how to test the strict role-based access control system.

## Overview

The EMR backend now implements strict RBAC using the `require_role()` dependency. This ensures that only users with specific roles can access protected endpoints.

## Role Hierarchy

- **admin** - Full system access
- **doctor** - Medical professional access
- **nurse** - Basic medical staff access

## Protected Endpoints

### 1. `/admin-only` - Admin Only
- **Allowed Roles:** `admin`
- **Description:** Strictly for administrators only

### 2. `/doctors-only` - Doctors and Admins
- **Allowed Roles:** `doctor`, `admin`
- **Description:** For medical decisions requiring doctor authorization

### 3. `/medical-staff-only` - All Medical Staff
- **Allowed Roles:** `admin`, `doctor`, `nurse`
- **Description:** For all authenticated medical staff

## Testing Steps

### Step 1: Create Test Users

```powershell
cd c:\Users\CK-2\Desktop\emr\backend

# Create users with different roles
python create_user.py --email admin@emr.com --password admin123 --role admin
python create_user.py --email doctor@emr.com --password doctor123 --role doctor
python create_user.py --email nurse@emr.com --password nurse123 --role nurse

# Verify users were created
python create_user.py --list
```

### Step 2: Start the Server

```powershell
python run.py
```

Server will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### Step 3: Test Access Control

#### Using Swagger UI (Recommended)

1. Open `http://localhost:8000/docs` in your browser
2. Click on the `/login` endpoint
3. Click "Try it out"
4. Enter credentials:
   - **username:** `admin@emr.com` (or other test user)
   - **password:** `admin123` (or corresponding password)
5. Click "Execute"
6. Copy the `access_token` from the response
7. Click the "Authorize" button at the top of the page
8. Enter: `Bearer <your_token>` (replace `<your_token>` with the copied token)
9. Click "Authorize" and then "Close"
10. Now test the protected endpoints

#### Using PowerShell/curl

**Login as Admin:**
```powershell
$response = Invoke-RestMethod -Uri "http://localhost:8000/login" -Method POST -Body @{username="admin@emr.com"; password="admin123"} -ContentType "application/x-www-form-urlencoded"
$adminToken = $response.access_token
```

**Login as Doctor:**
```powershell
$response = Invoke-RestMethod -Uri "http://localhost:8000/login" -Method POST -Body @{username="doctor@emr.com"; password="doctor123"} -ContentType "application/x-www-form-urlencoded"
$doctorToken = $response.access_token
```

**Login as Nurse:**
```powershell
$response = Invoke-RestMethod -Uri "http://localhost:8000/login" -Method POST -Body @{username="nurse@emr.com"; password="nurse123"} -ContentType "application/x-www-form-urlencoded"
$nurseToken = $response.access_token
```

**Test Admin-Only Endpoint:**
```powershell
# Admin - Should succeed (200 OK)
Invoke-RestMethod -Uri "http://localhost:8000/admin-only" -Headers @{Authorization="Bearer $adminToken"}

# Doctor - Should fail (403 Forbidden)
Invoke-RestMethod -Uri "http://localhost:8000/admin-only" -Headers @{Authorization="Bearer $doctorToken"}

# Nurse - Should fail (403 Forbidden)
Invoke-RestMethod -Uri "http://localhost:8000/admin-only" -Headers @{Authorization="Bearer $nurseToken"}
```

**Test Doctors-Only Endpoint:**
```powershell
# Admin - Should succeed (200 OK)
Invoke-RestMethod -Uri "http://localhost:8000/doctors-only" -Headers @{Authorization="Bearer $adminToken"}

# Doctor - Should succeed (200 OK)
Invoke-RestMethod -Uri "http://localhost:8000/doctors-only" -Headers @{Authorization="Bearer $doctorToken"}

# Nurse - Should fail (403 Forbidden)
Invoke-RestMethod -Uri "http://localhost:8000/doctors-only" -Headers @{Authorization="Bearer $nurseToken"}
```

**Test Medical Staff Endpoint:**
```powershell
# All roles should succeed (200 OK)
Invoke-RestMethod -Uri "http://localhost:8000/medical-staff-only" -Headers @{Authorization="Bearer $adminToken"}
Invoke-RestMethod -Uri "http://localhost:8000/medical-staff-only" -Headers @{Authorization="Bearer $doctorToken"}
Invoke-RestMethod -Uri "http://localhost:8000/medical-staff-only" -Headers @{Authorization="Bearer $nurseToken"}
```

## Expected Responses

### Success (200 OK)
```json
{
  "message": "Welcome to the admin-only area",
  "user": {
    "email": "admin@emr.com",
    "role": "admin",
    "id": 1
  },
  "access_level": "admin"
}
```

### Forbidden (403)
```json
{
  "detail": "Access denied. Required role(s): admin. Your role: nurse"
}
```

### Unauthorized (401)
```json
{
  "detail": "Could not validate credentials"
}
```

## Access Control Matrix

| Endpoint              | Admin | Doctor | Nurse |
|-----------------------|-------|--------|-------|
| `/admin-only`         | ✅    | ❌     | ❌    |
| `/doctors-only`       | ✅    | ✅     | ❌    |
| `/medical-staff-only` | ✅    | ✅     | ✅    |
| `/users/me`           | ✅    | ✅     | ✅    |

## How to Use `require_role()` in Your Code

### Example 1: Single Role
```python
@app.get("/admin-dashboard")
async def admin_dashboard(
    current_user: User = Depends(require_role(["admin"]))
):
    return {"message": "Admin dashboard"}
```

### Example 2: Multiple Roles
```python
@app.post("/prescriptions")
async def create_prescription(
    current_user: User = Depends(require_role(["doctor", "admin"]))
):
    return {"message": "Prescription created"}
```

### Example 3: Using in Dependencies List
```python
@app.delete("/users/{user_id}", dependencies=[Depends(require_role(["admin"]))])
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    # Only admins can reach this code
    return {"message": "User deleted"}
```

## Security Notes

- All endpoints require valid JWT tokens
- Tokens expire after 30 minutes (configurable in `.env`)
- Failed authentication attempts return 401 Unauthorized
- Failed authorization attempts return 403 Forbidden
- Role checks are performed on every request
- Inactive users are automatically rejected

## HIPAA Compliance Considerations

For production deployment, ensure:
1. Enable HTTPS/TLS for all communications
2. Implement audit logging for all access attempts
3. Add rate limiting to prevent brute force attacks
4. Use strong, randomly generated SECRET_KEY
5. Implement session management and token revocation
6. Add IP whitelisting for sensitive endpoints
7. Enable database encryption at rest
8. Implement comprehensive logging and monitoring
