# seed_orgchart.py
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.models.orgchart import Department, Position, EmployeePosition
from app.models.auth import User  # Assuming you have a User model

# --- 1. Create tables if not exist ---
Base.metadata.create_all(bind=engine)

# --- 2. Seed function ---
def seed_org_chart(db: Session):
    # Check if departments already exist
    if db.query(Department).first():
        print("Org chart already seeded.")
        return

    # --- Departments ---
    dept_qa = Department(name="Quality Assurance")
    dept_analytical = Department(name="Analytical Chemistry")
    dept_calibration = Department(name="Calibration Lab")

    db.add_all([dept_qa, dept_analytical, dept_calibration])
    db.commit()

    # --- Positions ---
    # QA Director (top position)
    qa_director = Position(
        title="QA Director",
        description="Leads QA department",
        department=dept_qa
    )

    # QA Manager reports to QA Director
    qa_manager = Position(
        title="QA Manager",
        description="Manages QA team",
        department=dept_qa,
        reports_to=qa_director
    )

    # Analyst reports to QA Manager
    senior_analyst = Position(
        title="Senior QA Analyst",
        description="Handles testing and reporting",
        department=dept_qa,
        reports_to=qa_manager
    )

    # Analytical Chemistry positions
    lab_director = Position(
        title="Lab Director",
        description="Leads Analytical Lab",
        department=dept_analytical
    )

    chemist = Position(
        title="Senior Chemist",
        description="Performs chemical analysis",
        department=dept_analytical,
        reports_to=lab_director
    )



    db.add_all([qa_director, qa_manager, senior_analyst, lab_director, chemist])
    db.commit()

    # --- Users (example, assuming you have User table) ---
    user1 = db.query(User).filter_by(email="alice@example.com").first()
    user2 = db.query(User).filter_by(email="bob@example.com").first()
    user3 = db.query(User).filter_by(email="carol@example.com").first()

    # --- Assign Users to Positions ---
    if user1:
        link1 = EmployeePosition(user=user1, position=qa_director, is_primary=True)
        db.add(link1)
    if user2:
        link2 = EmployeePosition(user=user2, position=qa_manager, is_primary=True)
        db.add(link2)
    if user3:
        link3 = EmployeePosition(user=user3, position=senior_analyst, is_primary=True)
        db.add(link3)

    db.commit()
    print("Org chart seeded successfully.")

# --- 3. Run seeding ---
if __name__ == "__main__":
    db = Session(bind=engine)
    try:
        seed_org_chart(db)
    finally:
        db.close()
