# seed_qms.py

import sys
import os
# Add project root to path to ensure app imports work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.qms import (
    Document, DocumentStatus, DocumentType,
    Audit, AuditType,
    NonConformity, NonConformitySeverity, NonConformityStatus,
    QualityObjective
)
from app.models.auth import User # To fetch user IDs
from datetime import date

# --- ⚠️ Configuration ---
# You need at least one user ID from your existing 'users' table to use for foreign keys.
# Update these with actual IDs from your database if necessary.
DEFAULT_USER_ID = 1 # ID for created_by, lead_auditor, etc.
APPROVED_USER_ID = 1 # ID for approved_by (can be the same as DEFAULT_USER_ID for seeding)


def seed_qms(db: Session):
    """Adds initial Quality Management System data to the database."""
    print("Starting QMS data seeding...")

    # --- 1. DOCUMENTS ---
    # Check if data already exists to prevent duplicate seeding
    if db.query(Document).count() == 0:
        documents_to_add = [
            Document(
                document_number="QMS-PROC-001",
                title="Control of Non-Conforming Work",
                document_type=DocumentType.PROCEDURE,
                version="2.0",
                status=DocumentStatus.APPROVED,
                description="Procedure for handling non-conforming items.",
                content="...",
                created_by_id=DEFAULT_USER_ID,
                approved_by_id=APPROVED_USER_ID,
                iso_clause="8.7"
            ),
            Document(
                document_number="QMS-FORM-010",
                title="Equipment Calibration Record",
                document_type=DocumentType.FORM,
                version="1.1",
                status=DocumentStatus.DRAFT,
                description="Form used to record equipment calibration details.",
                content="Initial draft for review.",
                created_by_id=DEFAULT_USER_ID
            ),
        ]
        db.add_all(documents_to_add)
        db.commit()
        print(f"✅ Created {len(documents_to_add)} Documents.")

    # --- 2. AUDITS ---
    if db.query(Audit).count() == 0:
        audits_to_add = [
            Audit(
                audit_number="AUD-2025-001",
                audit_type=AuditType.INTERNAL,
                title="Internal Audit of Calibration Process",
                scope="Review of equipment management and calibration.",
                lead_auditor_id=DEFAULT_USER_ID,
                status="completed",
                areas_audited=["Calibration Lab"],
                iso_clauses=["6.4", "7.5"]
            ),
        ]
        db.add_all(audits_to_add)
        db.commit()
        print(f"✅ Created {len(audits_to_add)} Audits.")

    # --- 3. NON-CONFORMITIES ---
    if db.query(NonConformity).count() == 0:
        ncs_to_add = [
            NonConformity(
                nc_number="NC-2025-005",
                title="Incorrect use of standard reference material",
                description="Technician used expired SRM for batch testing.",
                severity=NonConformitySeverity.MAJOR,
                status=NonConformityStatus.INVESTIGATING,
                source="internal",
                detected_date=date(2025, 12, 4),
                detected_by_id=DEFAULT_USER_ID,
                responsible_person_id=DEFAULT_USER_ID,
                iso_clause="7.5.3"
            ),
        ]
        db.add_all(ncs_to_add)
        db.commit()
        print(f"✅ Created {len(ncs_to_add)} Non-Conformities.")

    # --- 4. QUALITY OBJECTIVES ---
    if db.query(QualityObjective).count() == 0:
        qos_to_add = [
            QualityObjective(
                objective_number="QO-2025-001",
                title="Reduce Customer Complaints",
                description="Decrease the number of customer complaints by 10%.",
                measurable_target="90% or less of last year's total complaints.",
                responsible_person_id=DEFAULT_USER_ID,
                status="in_progress"
            ),
        ]
        db.add_all(qos_to_add)
        db.commit()
        print(f"✅ Created {len(qos_to_add)} Quality Objectives.")
        
    print("QMS Seeding complete.")


if __name__ == "__main__":
    db: Session = SessionLocal()
    try:
        # Check if the User table is not empty before seeding QMS data
        if db.query(User).first() is None:
            print("🛑 WARNING: User table is empty. QMS seeding requires user IDs for foreign keys.")
        else:
            seed_qms(db)
    except Exception as e:
        db.rollback()
        print(f"❌ An error occurred during seeding: {e}")
    finally:
        db.close()