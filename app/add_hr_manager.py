# add_hr_manager.py
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.database import SessionLocal
from app.models.auth import User, Role, RoleUser, RoleType

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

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
    role_obj = db.query(Role).filter(Role.name == role).first()
    if role_obj:
        role_link = RoleUser(user_id=user.id, role_id=role_obj.id)
        db.add(role_link)
        db.commit()

    print(f"[+] Created user '{email}' with role '{role.value}'")
    return user


def main():
    db = SessionLocal()
    try:
        sample_password = "102030"

        # Add HR user
        create_user(
            db,
            email="hr@lims.com",
            username="hr",
            first="Human",
            last="Resource",
            password=sample_password,
            role=RoleType.HR
        )

        # Add Manager user
        create_user(
            db,
            email="manager@lims.com",
            username="manager",
            first="Training",
            last="Manager",
            password=sample_password,
            role=RoleType.MANAGER
        )

        print("\n[✓] HR and Manager users added successfully!\n")
    finally:
        db.close()


if __name__ == "__main__":
    main()
