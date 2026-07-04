# Civistas AI - Smart Governance Platform (Part 1 Foundation)

Civistas AI is an enterprise-grade AI-powered Smart Governance Platform designed to streamline interactions between citizens and government administrations. This repository establishes the complete project foundation, database models, role-based JWT authentication, custom responsive user interface dashboards, and local/production deployment configurations.

**Author: Anjali Rout**

---

## Features Implemented in Part-1

- **Role-Based Authentication**: Secure sign-up and login gateways supporting five key roles:
  - **Citizen**: Submit complaints and track ticket status.
  - **Officer**: Manage assignments under specific departments.
  - **Department Head**: Coordinate departmental queues.
  - **Administrator**: Oversee system parameters and user access.
  - **Super Admin**: Complete database control.
- **SQLAlchemy ORM Layer**: Structured schema architecture with SQLite for development, automatically ready to plug in production PostgreSQL via environment configurations.
- **Dynamic Frontend Templates**: Bootstrap 5 layout paired with custom responsive CSS:
  - Landing UI showcasing floating cards and contact validation.
  - Centered glassmorphic login box with forgot password modal.
  - Role-specific sidebar dashboards incorporating responsive profile-updating AJAX inputs.
- **Robust Security Framework**:
  - Secure passwords using bcrypt hashing.
  - Signed HTTPOnly cookie tokens to prevent XSS-based hijacking.
  - Security headers middleware (CSP, clickjacking protection, sniffing blocking).
- **Deployment Packaging**: Production-grade Dockerfile binding dynamically to Google Cloud Run port environments.

---

## Project Structure

```text
CIVISTAS AI/
│
├── backend/                   # Reserved for advanced backend pipelines
│   └── .gitkeep
├── frontend/                  # Reserved for decoupled JS packages
│   └── .gitkeep
│
├── database/                  # Connection helper
│   ├── __init__.py
│   └── connection.py
│
├── models/                    # SQLAlchemy database tables
│   ├── __init__.py
│   ├── department.py
│   ├── profile.py
│   ├── role.py
│   └── user.py
│
├── auth/                      # JWT Hashing & dependencies
│   ├── __init__.py
│   ├── dependencies.py
│   └── jwt.py
│
├── routers/                   # Endpoint routers (API & UI Pages)
│   ├── __init__.py
│   ├── auth.py
│   ├── dashboard.py
│   └── pages.py
│
├── middleware/                # Security headers interceptor
│   ├── __init__.py
│   └── security.py
│
├── services/                  # Business database services
│   ├── __init__.py
│   └── user_service.py
│
├── utils/                     # Format helpers
│   ├── __init__.py
│   └── helpers.py
│
├── static/                    # Asset static files
│   ├── css/
│   │   └── style.css          # Custom styling & dark-theme variables
│   ├── js/
│   │   └── app.js             # Theme controllers & AJAX requests
│   └── images/
│       └── .gitkeep
│
├── templates/                 # Jinja2 layout templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard_citizen.html
│   ├── dashboard_officer.html
│   └── dashboard_admin.html
│
├── uploads/                   # User attachments directory (auto-created)
├── reports/                   # System generated reports (auto-created)
├── logs/                      # Log registries (auto-created)
│
├── app.py                     # App bootstrap launcher
├── config.py                  # Pydantic Settings manager
├── database.py                # Database engine setup
├── requirements.txt           # Python application dependencies
├── Dockerfile                 # Container script for deployment
├── docker-compose.yml         # Container coordinator
├── .env.example               # Environmental variables guide
└── .gitignore                 # Files excluded from git
```

---

## Environment Configuration

Configure the project by creating a `.env` file in the root directory. Use `.env.example` as a template:

```bash
# Server Port
PORT=8000
ENV=development

# JWT Secrets (generate with `openssl rand -hex 32`)
JWT_SECRET=4f68670df5ab31e8bcde769dfbf3553258db3a8f9fa41091b651030e461247ff
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Database URLs
# SQLite: sqlite:///./civistas.db
# PostgreSQL: postgresql://username:password@hostname:5432/databasename
DATABASE_URL=sqlite:///./civistas.db
```

---

## Installation & Running Locally

### Prerequisites

- Python 3.12+ Installed.

### Step 1: Clone and Set Up Virtual Environment

```bash
# Set up virtual environment
python -m venv venv

# Activate on Windows PowerShell
.\venv\Scripts\Activate.ps1
# OR Windows Command Prompt
.\venv\Scripts\activate.bat
# OR Linux/macOS
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run the Application

The database tables, default roles, departments, and seed administrator will be created automatically on startup.

```bash
python app.py
```

The portal will be active at: `http://localhost:8000`

- **Seed Administrator Credentials**:
  - **Username**: `admin`
  - **Password**: `adminpassword`

---

## Running with Docker & Compose

Ensure Docker Desktop is running.

### Using Docker Compose (Development)

Builds the container and mounts the workspace folder so changes to code reload instantly:

```bash
# Start containers
docker compose up --build

# Run in background
docker compose up -d

# Stop containers
docker compose down
```

### Using Standard Docker Commands (Production build)

```bash
# Build production image
docker build -t civistas-ai:latest .

# Run image mapping local port 8000
docker run -p 8000:8000 --env-file .env civistas-ai:latest
```

---

## GitHub Setup

To push this repository to GitHub:

```bash
# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "feat: establish Civistas AI Part-1 platform foundation"

# Set up remote repository and push
git branch -M main
git remote add origin https://github.com/<your-username>/civistas-ai.git
git push -u origin main
```

---

## Google Cloud Run Deployment

Google Cloud Run allows serverless container execution and handles scaling automatically.

### Option A: Build and Deploy from Local Machine (gcloud CLI)

Ensure you have installed the Google Cloud SDK and authenticated (`gcloud auth login`).

```bash
# 1. Configure default project ID
gcloud config set project <PROJECT_ID>

# 2. Build image via Cloud Build and deploy to Cloud Run in one command
gcloud run deploy civistas-ai \
    --source . \
    --region us-central1 \
    --allow-unauthenticated \
    --update-env-vars ENV=production,DATABASE_URL=postgresql://<db-user>:<db-password>@<db-host>/<db-name>,JWT_SECRET=<secure-random-secret>
```

Cloud Run will automatically pass a dynamic `PORT` environment variable. Our configuration reads this variable, enabling the container to run without any modifications.

### Option B: Continuous Deployment via GitHub Actions

1. In Google Cloud Console, create a Service Account with **Cloud Run Developer** and **Storage Admin** roles.
2. Generate a JSON Key for the Service Account and add it to your GitHub Repository Secrets as `GCP_SA_KEY`.
3. Save your GCP Project ID in GitHub Secrets as `GCP_PROJECT_ID`.
4. Deploy using a GitHub action workflow, building on push to the `main` branch.
