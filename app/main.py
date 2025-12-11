
from fastapi import FastAPI
from app.models import auth
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine

from app.routers import auth
from app.routers import equipment
from app.routers import calibration
from app.routers import maintenance
from app.routers import intermediate_check
from app.routers import equipment_dashboard
#employees
from app.routers import employees
from app.routers import hr
from app.routers import trainings
#qms
from app.routers import documents
from app.routers import audits
from app.routers import nonconformities
from app.routers import qms_dashboard
#users
from app.routers import users
#Orgchart
from app.routers import orgchart
from app.routers import departments
from app.routers import positions
from app.routers import employee_positions

from app.models import Base

from starlette.middleware.cors import CORSMiddleware  # <-- Import the middleware


app = FastAPI(
    title="QMS/LIMS API",
    description="API for Quality Management and Laboratory Information System"
)

origins = [
    "http://localhost:3000",   # Your Next.js frontend development server
    "http://127.0.0.1:3000",
    # Add your production frontend domain here when deploying!
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(equipment.router)
app.include_router(calibration.router)
app.include_router(maintenance.router)
app.include_router(intermediate_check.router)
app.include_router(equipment_dashboard.router)

app.include_router(employees.router)
app.include_router(hr.router)
app.include_router(trainings.router)

app.include_router(documents.router)
app.include_router(audits.router)
app.include_router(nonconformities.router)
app.include_router(qms_dashboard.router)
app.include_router(orgchart.router)
app.include_router(departments.router)
app.include_router(positions.router)
app.include_router(employee_positions.router)

app.include_router(users.router)



