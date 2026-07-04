import uvicorn
import sys, os
# Ensure project root is in PYTHONPATH for local imports
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from config import settings
from database import engine, Base, SessionLocal
from middleware.security import SecurityHeadersMiddleware
from utils.helpers import format_datetime

# Import models to ensure metadata registration
from models import Role, Department, User, Profile
from auth.jwt import hash_password

# Import routers
from routers import pages, auth, dashboard, incidents, complaints, analytics
# Optional routers (may not exist in this stage)
try:
    from routers import realtime
except ImportError:
    pass
try:
    from routers import copilot
except ImportError:
    pass
try:
    from routers import reports
except ImportError:
    pass
try:
    from routers import search
except ImportError:
    pass
try:
    from routers import admin
except ImportError:
    pass

# Register Custom Filters on Jinja2 Environment
pages.templates.env.filters["format_datetime"] = format_datetime

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan manager handling database table creations and seed records on startup."""
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    
    # Run Seeds
    db = SessionLocal()
    try:
        # Seed Roles
        default_roles = [
            ("Citizen", "Citizen public account to register issues"),
            ("Officer", "Departmental worker assigned to issues"),
            ("Department Head", "Manager supervising department queue"),
            ("Administrator", "System Administrator supervising platform"),
            ("Super Admin", "Full database and server owner access")
        ]
        
        db_roles = []
        for name, desc in default_roles:
            role = db.query(Role).filter(Role.name == name).first()
            if not role:
                role = Role(name=name, description=desc)
                db.add(role)
                db.commit()
                db.refresh(role)
            db_roles.append(role)
            
        # Seed Departments
        default_depts = [
            ("Water & Sewerage", "WATER", "Water lines, pipeline leakages, drainage, and sewer management"),
            ("Waste & Sanitation", "SANITATION", "Garbage collection, public dump disposal, cleaning schedules"),
            ("Roads & Infrastructure", "ROADS", "Pothole repair, pavements, speed bumps, traffic lights"),
            ("Public Safety & Lights", "SAFETY", "Street light outage, public cameras, warning indicators"),
            ("Parks & Recreation", "PARKS", "Public park benches, playground maintenance, trees and grass"),
            ("General Administration", "ADMIN", "General administrative and civic coordination duties")
        ]
        
        for name, code, desc in default_depts:
            dept = db.query(Department).filter(Department.code == code).first()
            if not dept:
                dept = Department(name=name, code=code, description=desc)
                db.add(dept)
                db.commit()
                
        # Seed Administrator User
        admin_user = db.query(User).filter(User.username == "admin").first()
        if not admin_user:
            admin_role = db.query(Role).filter(Role.name == "Super Admin").first()
            if not admin_role:
                admin_role = db_roles[-1] # fallback to Super Admin role
                
            admin_user = User(
                username="admin",
                email="admin@civistas.gov",
                hashed_password=hash_password("adminpassword"),
                role_id=admin_role.id,
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
            
            # Create Profile for seed Administrator
            admin_profile = Profile(
                user_id=admin_user.id,
                full_name="Anjali Rout",
                phone_number="+91 9876543210",
                address="Civic Headquarters, Delhi, India",
                bio="Senior Cloud Architect & Lead Developer of Civistas AI"
            )
            db.add(admin_profile)
            db.commit()
            
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()
        
    yield

# Initialize FastAPI App
app = FastAPI(
    title="Civistas AI",
    description="Smart Governance Platform Foundation API",
    version="1.0.0",
    lifespan=lifespan
)

# Register Custom Filters on Jinja2 Environment
pages.templates.env.filters["format_datetime"] = format_datetime

# Add Security Headers Middleware
app.add_middleware(SecurityHeadersMiddleware)

# Configure CORS for API integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Adjust origins in production config
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
)

# Mount Static Assets Directory
app.mount("/static", StaticFiles(directory="static"), name="static")

# Mount Routers
app.include_router(pages.router)
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(incidents.router)
app.include_router(complaints.router)

if __name__ == "__main__":
    # In production, Cloud Run passes PORT env variable
    uvicorn.run("app:app", host="0.0.0.0", port=settings.PORT, reload=(settings.ENV == "development"))
