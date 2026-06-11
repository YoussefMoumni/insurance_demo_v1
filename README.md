# Socle PRN Assurance — Product Page Generation Platform

A controlled content-generation platform that identifies insurance products from the Socle PRN Assurance source context and produces one dedicated promotional product page per identified product.

## Architecture

The platform is designed around strict compliance constraints: output content must remain fully grounded in the source context and must not introduce unsupported features, benefits, guarantees, exclusions, or coverage details.

### Backend

- **Framework**: FastAPI (Python 3.10+)
- **Database**: SQLite (default) / PostgreSQL (configurable)
- **ORM**: SQLAlchemy 2.0
- **Auth**: JWT with bcrypt

### Frontend

- **Framework**: React 18 + TypeScript
- **Build**: Vite
- **Styling**: Tailwind CSS
- **Router**: React Router v6

## Features

- **Source Ingestion**: Retrieve and parse authoritative context
- **Product Extraction**: Identify insurance products with evidence
- **Bilingual Composition**: Generate French descriptions and English translations
- **Page Rendering**: Create dedicated HTML/CSS per product
- **Validation**: Enforce compliance and quality rules
- **Review Workflow**: Approval process before export
- **Export**: Package approved pages for publication
- **Audit Trail**: Complete provenance tracking

## Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- npm

## Quick Start

### Option 1: Auto-start (Recommended)

**macOS/Linux:**
```bash
chmod +x start.sh stop.sh
./start.sh
```

**Windows:**
```cmd
start.bat
```

The startup script will:
- Check prerequisites
- Create virtual environment
- Install dependencies
- Seed the database
- Start backend on http://localhost:9000
- Start frontend on http://localhost:5173

### Option 2: Manual Start

**Backend:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install .
python -m app.seed  # Seed database
uvicorn app.main:app --reload --port 9000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Default Credentials

- **Admin**: admin@example.com / admin123
- **Reviewer**: reviewer@example.com / reviewer123
- **User**: user@example.com / user123

## Usage

### 1. Start Ingestion

Navigate to **Ingestion** and submit the context ID `ctx_85fb074acc1c` to retrieve the source context and extract products.

### 2. Process Products

Go to **Products** to manage the product pipeline:
- **Compose**: Generate bilingual content from evidence
- **Render**: Create HTML/CSS page artifacts
- **Validate**: Run compliance checks
- **Approve**: Mark for export (requires reviewer role)
- **Export**: Package approved products

### 3. Review Generated Pages

Rendered HTML/CSS files are stored in `backend/generated_pages/`. Exported packages are in `backend/exports/`.

## Configuration

### Database

Set the `DATABASE_URL` environment variable to use PostgreSQL:

```bash
export DATABASE_URL="postgresql://user:password@localhost/dbname"
./start.sh
```

### CORS

Update `backend/.env`:

```
CORS_ORIGINS=http://localhost:5173,https://yourdomain.com
```

### API URL

Update `frontend/.env`:

```
VITE_API_URL=http://localhost:9000
```

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:9000/docs
- ReDoc: http://localhost:9000/redoc

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI application
│   │   ├── models.py        # Database models
│   │   ├── routes.py        # API endpoints
│   │   ├── auth.py          # Authentication
│   │   ├── services/        # Business logic
│   │   └── seed.py          # Database seeding
│   └── pyproject.toml       # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── pages/           # React pages
│   │   ├── components/      # Reusable components
│   │   ├── contexts/        # React contexts
│   │   └── services/        # API client
│   └── package.json         # Node dependencies
├── start.sh / start.bat     # Startup scripts
└── stop.sh / stop.bat       # Shutdown scripts
```

## Stopping Services

**macOS/Linux:**
```bash
./stop.sh
```

**Windows:**
```cmd
stop.bat
```

Or press `Ctrl+C` in the terminal running start.sh/start.bat.

## Development

### Backend Tests

```bash
cd backend
pip install pytest pytest-cov httpx
pytest tests/ -v
```

### Frontend Build

```bash
cd frontend
npm run build
```

### Linting

```bash
# Backend
cd backend
pip install ruff
ruff check app/

# Frontend
cd frontend
npm run lint  # (add lint script to package.json if needed)
```

## Design Compliance

The implementation follows the High-Level and Low-Level Design specifications:
- Modular service architecture (ingestion, composition, rendering, validation, review, export)
- Evidence-backed content generation
- Bilingual content pairing (French → English)
- Dedicated HTML/CSS per product
- State machine workflow
- Complete audit trail
- Source traceability

UI follows the wireframe design specifications with:
- Exact color palette and typography
- Layout structure and spacing
- Navigation and user flows
- Compliance-first presentation

## License

Proprietary - Socle PRN Assurance

## Support

For issues or questions, contact the development team.
