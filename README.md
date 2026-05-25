# ESGBreathe

ESGBreathe is a prototype ESG emissions ingestion and review application. It uses a Django + Django REST Framework backend and a React frontend to ingest SAP exports, utility readings, and travel data, normalize emissions into standard units, and let tenant-scoped analysts review and approve records.

## Project Layout

```text
backend/    Django, Django REST Framework, ingestion logic, tests
frontend/   React app created in the style of create-react-app
docker-compose.yml
```

## Backend Setup

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API runs at `http://localhost:8000/api/`.

Useful endpoints:

- `POST /api/auth/login/`
- `GET /api/auth/me/`
- `GET /api/emissions/`
- `GET /api/emissions/summary/`
- `POST /api/sap_upload/`
- `POST /api/utility_upload/`
- `GET /api/fetch_travel/`

Sample ingestion files live in `backend/sample_data/`.

## Frontend Setup

```bash
cd frontend
npm install
npm start
```

The React app runs at `http://localhost:3000` and proxies API calls to the backend.

## Tests

Backend:

```bash
cd backend
pytest
```

Frontend:

```bash
cd frontend
npm test
```

## Docker Development

```bash
docker-compose up --build
```

Services:

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:3000`
- Postgres: `localhost:5432`

## Deployment Notes

For Heroku or a similar container platform:

1. Set environment variables such as `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DATABASE_URL`, and `ALLOWED_HOSTS`.
2. Run migrations during release: `python manage.py migrate`.
3. Serve the frontend as a static build or deploy it as a separate web service.
4. For Docker-based hosts, build and run the services with `docker-compose up -d`.

## Page Descriptions

- Login: username and password fields that exchange credentials for a DRF auth token.
- Dashboard: compact summaries of emission records grouped by source and scope.
- SAP Upload: CSV upload form for SAP fuel exports.
- Utility Upload: CSV upload form for meter readings.
- Review Table: pending records with source, scope, amount, units, timestamp, and an approve action.

