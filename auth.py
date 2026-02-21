from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, schemas
from ..dependencies import get_db

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=schemas.Token)
def login(user_data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == user_data.email).first()
    if not user or user.password_hash != user_data.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    return {
        "access_token": user.username, 
        "token_type": "bearer",
        "role": user.role.value,
        "username": user.username,
        "email": user.email
    }

@router.post("/forgot-password")
def forgot_password(data: dict, db: Session = Depends(get_db)):
    email = data.get("email")
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Email not registered")
    
    # In a real app, generate a unique token. For hackathon demo, we'll use email as token.
    token = user.email
    reset_link = f"http://localhost:5173/reset-password?token={token}"
    
    # Print to console for the presenter to see
    print("\n" + "="*50)
    print(f"📧 DEMO EMAIL SENT TO: {email}")
    print(f"🔗 RESET LINK: {reset_link}")
    print("="*50 + "\n")
    
    return {
        "message": "Protocol: SMTP Handshake Success",
        "demo_link": reset_link  # Sending it back so the UI can show it directly for the demo
    }

@router.post("/reset-password")
def reset_password(data: dict, db: Session = Depends(get_db)):
    token = data.get("token")
    new_password = data.get("new_password")
    
    # In demo, token is the email
    user = db.query(models.User).filter(models.User.email == token).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
        
    user.password_hash = new_password
    db.commit()
    return {"message": "Password updated successfully. You can now login."}

@router.post("/register", response_model=schemas.User)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = models.User(
        username=user.username,
        email=user.email,
        password_hash=user.password,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
