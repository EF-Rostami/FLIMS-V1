from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


# --- 1. Department Model ---
class Department(Base):
    """Represents a functional area within the lab (e.g., Analytical Chemistry, QA, Calibration)."""
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    
    # Relationship to positions in this department
    positions = relationship("Position", back_populates="department")
    
    # Optional: Relationship back to users if you want to assign a department head
    # head_user_id = Column(Integer, ForeignKey("users.id"), nullable=True) 


# --- 2. Position Model (The Hierarchy Builder) ---
class Position(Base):
    """Represents a defined role/job title in the organization (e.g., Lab Director, Senior Analyst)."""
    __tablename__ = "positions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)

    # --- Structural Hierarchy ---
    # This Foreign Key builds the tree: a position reports to another position.
    reports_to_position_id = Column(Integer, ForeignKey("positions.id"), nullable=True)
    
    # Relationship to the parent position
    reports_to = relationship(
        "Position", 
        remote_side=[id], # Indicates that the 'id' of the Position is the remote side
        back_populates="subordinate_positions", 
        uselist=False # A position reports to only one position
    )
    
    # Relationship to all child positions that report to this one
    subordinate_positions = relationship(
        "Position", 
        back_populates="reports_to", 
        cascade="all, delete-orphan",
    )

    # --- Department Link ---
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    department = relationship("Department", back_populates="positions")
    
    # --- Employee Link (through EmployeePosition) ---
    employee_links = relationship("EmployeePosition", back_populates="position")


# --- 3. EmployeePosition Model (The Association Table) ---
class EmployeePosition(Base):
    """Links a User (employee) to a Position. Used to handle one-to-many relationships."""
    __tablename__ = "employee_positions"

    id = Column(Integer, primary_key=True, index=True)
    
    # The two foreign keys for the association
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    position_id = Column(Integer, ForeignKey("positions.id"), nullable=False)
    
    # Allows a user to hold multiple positions, but only one primary (for email signature, etc.)
    is_primary = Column(Boolean, default=True, nullable=False)

    # Relationships back to the linked models
    user = relationship("User", back_populates="position_links")
    position = relationship("Position", back_populates="employee_links")