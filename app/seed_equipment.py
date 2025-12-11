from datetime import date, datetime, timedelta
from app.database import SessionLocal
from app.models.equipment import (
    Equipment,
    Calibration,
    Maintenance,
    IntermediateCheck,
    EquipmentStatus,
    CalibrationStatus,
    MaintenanceType,
    MaintenanceStatus
)
from app.models.auth import User


def seed_equipment():
    db = SessionLocal()

    print("🔍 Checking for existing equipment...")

    # If equipment exists, do not seed again
    if db.query(Equipment).count() > 0:
        print("✅ Equipment already exists. Skipping seeding.")
        db.close()
        return

    # Get first user as creator
    user = db.query(User).first()
    if not user:
        print("❌ ERROR: No users found. Create a user before seeding.")
        db.close()
        return

    print("🛠 Creating sample equipment...")

    eq1 = Equipment(
        equipment_id="EQ-1001",
        name="Digital Vernier Caliper",
        manufacturer="Mitutoyo",
        model="500-196-30",
        serial_number="VC-2024-001",
        category="Measuring",
        location="Lab A",
        purchase_date=date(2022, 5, 1),
        warranty_expiry=date(2025, 5, 1),
        status=EquipmentStatus.OPERATIONAL,
        calibration_frequency_days=365,
        last_calibration_date=date(2024, 1, 10),
        next_calibration_date=date(2025, 1, 10),
        maintenance_frequency_days=180,
        last_maintenance_date=date(2024, 6, 15),
        next_maintenance_date=date(2024, 12, 15),
        intermediate_check_frequency_days=90,
        last_intermediate_check_date=date(2024, 3, 1),
        next_intermediate_check_date=date(2024, 6, 1),
        specifications="Range: 0–150mm, Accuracy: ±0.02mm",
        notes="Used for precision measurements.",
        created_by=user.id
    )

    db.add(eq1)
    db.commit()
    db.refresh(eq1)

    print("📏 Adding calibration record...")

    calibration1 = Calibration(
        equipment_id=eq1.id,
        calibration_date=date(2024, 1, 10),
        due_date=date(2025, 1, 10),
        next_calibration_date=date(2025, 1, 10),
        performed_by=user.id,
        external_provider="External Metrology Lab",
        certificate_number="CERT-2024-001",
        status=CalibrationStatus.PASSED,
        standard_used="Gauge Block Set",
        measurement_uncertainty="±0.01mm",
        temperature=23.5,
        humidity=45.0,
        results="All readings within tolerance.",
        deviations="None",
        corrections_applied="None",
        certificate_file_path="/files/calibration/cert-2024-001.pdf",
    )

    db.add(calibration1)

    print("🔧 Adding maintenance record...")

    maintenance1 = Maintenance(
        equipment_id=eq1.id,
        maintenance_type=MaintenanceType.PREVENTIVE,
        status=MaintenanceStatus.COMPLETED,
        scheduled_date=date(2024, 6, 10),
        start_date=datetime(2024, 6, 10, 10, 0),
        completion_date=datetime(2024, 6, 10, 12, 0),
        next_maintenance_date=date(2024, 12, 10),
        performed_by=user.id,
        description="Routine preventive maintenance.",
        work_performed="Lubrication, cleaning, accuracy check.",
        parts_replaced="None",
        cost=50.0,
        downtime_hours=2.0,
        findings="No issues.",
        recommendations="Continue standard maintenance cycle."
    )

    db.add(maintenance1)

    print("📘 Adding intermediate check record...")

    check1 = IntermediateCheck(
        equipment_id=eq1.id,
        check_date=date(2024, 3, 1),
        next_check_date=date(2024, 6, 1),
        performed_by=user.id,
        functional_test_passed=True,
        accuracy_check_passed=True,
        visual_inspection_passed=True,
        overall_status=CalibrationStatus.PASSED,
        reference_value=50.00,
        measured_value=50.01,
        deviation=0.01,
        acceptable_range="±0.02mm",
        findings="All checks OK.",
        corrective_actions="None"
    )

    db.add(check1)

    db.commit()

    print("🎉 SEEDING COMPLETE: Equipment, calibration, maintenance, and check added.")
    db.close()


if __name__ == "__main__":
    seed_equipment()
