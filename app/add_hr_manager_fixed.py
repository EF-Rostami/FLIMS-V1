# add_hr_manager_fixed.py
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.database import SessionLocal
from app.models.auth import User, Role, RoleUser, RoleType

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

def add_user_with_role(db: Session, email, username, first, last, password, role: RoleType):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        # Create user if doesn't exist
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
        print(f"[+] Created user '{email}'")
    else:
        print(f"[i] User '{email}' already exists")

    # Assign role if not assigned
    role_obj = db.query(Role).filter(Role.name == role).first()
    role_link = db.query(RoleUser).filter(
        RoleUser.user_id == user.id, RoleUser.role_id == role_obj.id
    ).first()
    if not role_link:
        db.add(RoleUser(user_id=user.id, role_id=role_obj.id))
        db.commit()
        print(f"[+] Assigned role '{role.value}' to user '{email}'")
    else:
        print(f"[i] User '{email}' already has role '{role.value}'")


def main():
    db = SessionLocal()
    try:
        sample_password = "102030"
        add_user_with_role(db, "hr@lims.com", "hr", "Human", "Resource", sample_password, RoleType.HR)
        add_user_with_role(db, "manager@lims.com", "manager", "Training", "Manager", sample_password, RoleType.MANAGER)
        print("\n[✓] HR and Manager users processed successfully!\n")
    finally:
        db.close()


if __name__ == "__main__":
    main()
