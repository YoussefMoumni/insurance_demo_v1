# Quick Start Guide — Socle PRN Assurance Platform

## 🚀 Start the Application

### macOS/Linux
```bash
./start.sh
```

### Windows
```cmd
start.bat
```

## 🔑 Default Login Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@example.com | admin123 |
| Reviewer | reviewer@example.com | reviewer123 |
| User | user@example.com | user123 |

## 📍 URLs

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:9000
- **API Docs**: http://localhost:9000/docs

## 🔄 Typical Workflow

### 1. Login
Open http://localhost:5173 and login with admin credentials.

### 2. Start Ingestion
1. Navigate to **Ingestion** page
2. Enter Context ID: `ctx_85fb074acc1c`
3. Click **Start Ingestion**
4. Wait for products to be extracted

### 3. Process Products
Navigate to **Products** page. For each product:

1. Click **Compose Content** → Generates French + English text
2. Click **Render Page** → Creates HTML + CSS files
3. Click **Validate** → Runs compliance checks
4. Click **Approve** → Marks ready for export (requires reviewer role)

### 4. Export Products
1. Select approved products (checkboxes)
2. Click **Export** button
3. Package is created in `backend/exports/`

## 📁 Generated Files

- **HTML/CSS**: `backend/generated_pages/`
- **Export Packages**: `backend/exports/`
- **Database**: `backend/app.db` (SQLite)

## 🛑 Stop the Application

### macOS/Linux
```bash
./stop.sh
```

### Windows
```cmd
stop.bat
```

Or press `Ctrl+C` in the terminal.

## 🔧 Configuration

### Use PostgreSQL Instead of SQLite
```bash
export DATABASE_URL="postgresql://user:password@localhost/dbname"
./start.sh
```

### Change Ports
Ports are automatically detected. To force specific ports:

**Backend** (edit `backend/.env`):
```
PORT=9000
```

**Frontend** (edit `frontend/.env`):
```
VITE_API_URL=http://localhost:9000
```

## 📊 Product Statuses

| Status | Meaning | Next Action |
|--------|---------|-------------|
| extracted | Product found in source | Compose Content |
| composed | Bilingual text ready | Render Page |
| rendered | HTML/CSS generated | Validate |
| validated | Passed compliance checks | Approve |
| approved | Ready for publication | Export |
| exported | Packaged and delivered | Done |

## 🆘 Troubleshooting

### Port Already in Use
The start script will automatically find available ports. Check the output:
```
Starting backend on http://localhost:9001  ← Note the port
Starting frontend on http://localhost:5174
```

### Import Errors
```bash
cd backend
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install . --force-reinstall
```

### Build Errors
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Database Reset
```bash
rm backend/app.db
./start.sh  # Will recreate and reseed
```

## 📚 More Information

See `README.md` for complete documentation.
See `IMPLEMENTATION_SUMMARY.md` for technical details.
