[README.md](https://github.com/user-attachments/files/35981142/README.md)
# Patient app (3-tier practice project)

Use made-up data only. The app has no login.

| Tier     | Folder / image   | Port | Health paths                  |
|----------|------------------|------|-------------------------------|
| Frontend | frontend/        | 8080 | /healthz                      |
| Backend  | backend/         | 5000 | /api/healthz, /api/readyz     |
| Database | postgres:17      | 5432 | pg_isready                    |

## Environment variables

Frontend: BACKEND_URL (example: http://backend:5000)

Backend: DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD

Database: POSTGRES_DB=patients, POSTGRES_PASSWORD=<your password>

## Start command inside each image

Frontend: gunicorn --bind 0.0.0.0:8080 app:app
Backend:  gunicorn --bind 0.0.0.0:5000 app:app

## Routing

Path based: /api -> backend, / -> frontend (list /api first).

Host based: patient.local -> frontend, api.patient.local -> backend.
Without a domain, test with:

    curl -H "Host: api.patient.local" http://<ALB-DNS-NAME>/api/patients

## API

    curl http://localhost:5000/api/patients
    curl -X POST http://localhost:5000/api/patients \
      -H "Content-Type: application/json" \
      -d '{"name":"Test Patient","age":30,"ailment":"Fever"}'
