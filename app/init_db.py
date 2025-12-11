# init_db.py

import sys
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.database import SessionLocal, engine, Base
from app.models.auth import  User, Role, RoleUser, RoleType


pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


# -----------------------------
# Create database tables
# -----------------------------
def create_tables():
    Base.metadata.create_all(bind=engine)


# -----------------------------
# Create roles if missing
# -----------------------------
def seed_roles(db: Session):
    for role in RoleType:
        existing = db.query(Role).filter(Role.name == role.value).first()
        if not existing:
            db.add(Role(name=role.value, description=f"{role.value.replace('_', ' ').title()} role"))
            print(f"[+] Role created: {role.value}")
    db.commit()


# -----------------------------
# Utility - Create user if not exists
# -----------------------------
def create_user(db: Session, email, username, first, last, password, role: RoleType):
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        print(f"[i] User '{email}' already exists. Skipping.")
        return existing_user

    user = User(
        email=email,
        username=username,
        firstName=first,
        lastName=last,
        password_hash=pwd_context.hash(password),
        is_active=True,
        is_verified=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Assign role
    role_obj = db.query(Role).filter(Role.name == role.value).first()
    if role_obj:
        role_link = RoleUser(user_id=user.id, role_id=role_obj.id)
        db.add(role_link)
        db.commit()

    print(f"[+] Created user '{email}' with role '{role.value}'")
    return user


# -----------------------------
# Seed sample users for each role
# -----------------------------
# -----------------------------
# Seed all users safely
# -----------------------------
def seed_users(db: Session):
    sample_password = "102030"  # you may change this

    users_to_create = [
        {
            "email": "hr@lims.com",
            "username": "hr",
            "first": "Human",
            "last": "Resource",
            "role": RoleType.HR
        },
        {
            "email": "manager@lims.com",
            "username": "manager",
            "first": "Training",
            "last": "Manager",
            "role": RoleType.MANAGER
        },
        {
            "email": "admin@lims.com",
            "username": "admin",
            "first": "System",
            "last": "Admin",
            "role": RoleType.ADMIN
        },
        {
            "email": "qm@lims.com",
            "username": "qmanager",
            "first": "Quality",
            "last": "Manager",
            "role": RoleType.QUALITY_MANAGER
        },
        {
            "email": "tm@lims.com",
            "username": "tmanager",
            "first": "Technical",
            "last": "Manager",
            "role": RoleType.TECHNICAL_MANAGER
        },
        {
            "email": "tech@lims.com",
            "username": "technician",
            "first": "Lab",
            "last": "Technician",
            "role": RoleType.TECHNICIAN
        },
        {
            "email": "review@lims.com",
            "username": "reviewer",
            "first": "Doc",
            "last": "Reviewer",
            "role": RoleType.REVIEWER
        },
        {
            "email": "viewer@lims.com",
            "username": "viewer",
            "first": "Data",
            "last": "Viewer",
            "role": RoleType.VIEWER
        },
        {
            "email": "auditor@lims.com",
            "username": "auditor",
            "first": "External",
            "last": "Auditor",
            "role": RoleType.AUDITOR
        },
        {
            "email": "customer@lims.com",
            "username": "customer",
            "first": "Valued",
            "last": "Customer",
            "role": RoleType.CUSTOMER
        }

    ]

    for user_data in users_to_create:
        create_user(
            db,
            email=user_data["email"],
            username=user_data["username"],
            first=user_data["first"],
            last=user_data["last"],
            password=sample_password,
            role=user_data["role"]
        )

# -----------------------------
# Run initialization
# -----------------------------
def init():
    db = SessionLocal()
    try:
        print("\n=== Initializing database ===")
        create_tables()
        seed_roles(db)
        seed_users(db)
        print("\n[✓] Database initialization complete!\n")
    finally:
        db.close()


if __name__ == "__main__":
    init()
