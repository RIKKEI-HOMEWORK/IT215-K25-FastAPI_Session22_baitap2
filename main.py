from fastapi import FastAPI, Header, HTTPException

from pydantic import BaseModel

from .database import (
    init_db,
    find_user,
    create_user
)

from .security import (
    hash_password,
    verify_password,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_SECONDS
)

from .auth import (
    get_current_user,
    require_doctor
)


app = FastAPI(
    title="MedCare E-Prescription API",
    description="Hệ thống xác thực bác sĩ và dược sĩ",
    version="1.0.0"
)


init_db()


class RegisterRequest(BaseModel):
    username: str
    password: str
    role: str


class LoginRequest(BaseModel):
    username: str
    password: str


class PrescriptionRequest(BaseModel):
    patient_name: str
    medicine: str
    dosage: str


@app.post("/api/v1/medical/register")
def register(data: RegisterRequest):

    username = data.username.strip()

    if not username or not data.password:
        raise HTTPException(
            status_code=400,
            detail="Username và password không được để trống"
        )

    if data.role not in ["doctor", "pharmacist"]:
        raise HTTPException(
            status_code=400,
            detail="Role chỉ có thể là doctor hoặc pharmacist"
        )

    existing_user = find_user(username)

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username đã tồn tại"
        )

    hashed_password = hash_password(data.password)

    user_id = create_user(
        username,
        hashed_password,
        data.role
    )

    return {
        "message": "Đăng ký thành công",
        "user_id": user_id,
        "username": username,
        "role": data.role
    }


@app.post("/api/v1/medical/login")
def login(data: LoginRequest):

    user = find_user(data.username)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Thông tin đăng nhập không chính xác"
        )

    if not verify_password(
        data.password,
        user["hashed_password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Thông tin đăng nhập không chính xác"
        )

    access_token = create_access_token(
        user["username"],
        user["role"]
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user["role"],
        "expires_in": ACCESS_TOKEN_EXPIRE_SECONDS
    }


@app.post("/api/v1/prescriptions")
def create_prescription(
    data: PrescriptionRequest,
    authorization: str | None = Header(default=None)
):

    user = get_current_user(authorization)

    require_doctor(user)

    return {
        "message": "Tạo đơn thuốc thành công",
        "doctor": user["username"],
        "patient": data.patient_name,
        "medicine": data.medicine,
        "dosage": data.dosage
    }


@app.get("/api/v1/prescriptions/view")
def view_prescriptions(
    authorization: str | None = Header(default=None)
):

    user = get_current_user(authorization)

    return {
        "message": "Được phép xem đơn thuốc",
        "username": user["username"],
        "role": user["role"],
        "prescriptions": [
            {
                "id": 1,
                "patient": "Nguyen Van A",
                "medicine": "Paracetamol",
                "status": "Pending"
            },
            {
                "id": 2,
                "patient": "Tran Thi B",
                "medicine": "Amoxicillin",
                "status": "Pending"
            }
        ]
    }


@app.get("/")
def root():

    return {
        "message": "MedCare E-Prescription API is running"
    }