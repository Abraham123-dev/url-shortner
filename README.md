# URL Shortener

A small learning project for turning long web addresses into shorter links.

## Technology stack

- **Python** for the application code.
- **FastAPI** for the web API, with **Uvicorn** to run it locally.
- **Pydantic** to validate submitted URLs.
- **Psycopg 3** with parameterized SQL to communicate with PostgreSQL.
- **Neon PostgreSQL** to store URL mappings.
- **python-dotenv** to load the local database connection setting.
- **Next.js and TypeScript** for the web interface.
- **Geist** for the interface font.

## What works today

- The API accepts a web address at `POST /urls`.
- It creates a short code and saves the address in Neon PostgreSQL.
- It returns the saved address and the short link.
- Visiting a saved short link redirects to its original address.
- `GET /` shows a welcome message.
- The frontend lets you submit a URL, view the short link, and copy it.

## How the current system works

```text
You enter a long address in the Next.js page
          |
          v
The page sends it to the FastAPI API
          |
          v
The app checks the address and makes a short code
          |
          v
The database saves the address and its short code
          |
          v
The page shows the new short link
```

### What each part does

- `backend/app/main.py` starts the FastAPI application.
- `backend/app/routes/urls.py` handles incoming web requests.
- `backend/app/models/schemas.py` checks that submitted addresses are valid.
- `backend/app/services/url_service.py` creates short codes and coordinates saving.
- `backend/app/repositories/url_repository.py` reads and writes URL records.
- `backend/app/database.py` connects the application to PostgreSQL.
- `backend/schema.sql` describes the URL table.
- `backend/init_db.py` creates the table in the configured database.
- `frontend/src/app/page.tsx` contains the URL form and API request.
- `frontend/src/app/page.module.css` styles the page.

## Project layout

```text
url-shortner/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── database.py
│   │   └── main.py
│   ├── init_db.py
│   └── schema.sql
├── frontend/
│   ├── src/
│   │   └── app/
│   │       ├── page.tsx
│   │       ├── page.module.css
│   │       ├── globals.css
│   │       └── layout.tsx
│   ├── package.json
│   └── tsconfig.json
├── .env                     # Private settings; do not share or commit
├── .gitignore
├── pytest.ini
├── requirements.txt
├── requirements_dev.txt
├── tests/
│   ├── test_api.py
│   └── test_url_service.py
└── README.md
```

## Run it locally

Open PowerShell in the project folder. Install the packages:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Put your Neon connection string in the root `.env` file:

```text
DATABASE_URL=your_neon_connection_string
```

Keep the connection string private. Then create the database table:

```powershell
.\venv\Scripts\python.exe backend\init_db.py
```

Start the development server:

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

Open <http://127.0.0.1:8000/docs> to try the API. Choose `POST /urls` and send:

```json
{
  "original_url": "https://example.com"
}
```

In a second PowerShell terminal, start the frontend:

```powershell
Set-Location C:\Users\USER\url-shortner\frontend
npm install
npm run dev
```

Open <http://localhost:3000>. The frontend uses
`http://127.0.0.1:8000` as its default API address. To change it, set
`NEXT_PUBLIC_API_BASE_URL` in `frontend/.env.local`. This is a public API
address, not a place for secrets. The backend currently allows local frontend
origins on ports `3000`. For deployment, set `FRONTEND_ORIGIN` on the backend
to the exact frontend origin, such as `https://your-site.vercel.app`. Do not
include a path or trailing slash.

## Run the tests

Install the development and test packages:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements_dev.txt
```

Run the test suite from the project root:

```powershell
.\venv\Scripts\python.exe -m pytest
```

The unit and API tests use fake database results, so they do not write to Neon.
They check URL validation, short-code generation and collision retries, API
responses, and the create-then-redirect flow. A separate test against a real
PostgreSQL test database has not been added yet.

## Where the design can grow

The simple design is enough for the current learning project. If the project
gets more users, it could grow gradually:

```text
Users
  |
  v
Traffic distributor
  |
  +---- FastAPI app
  +---- FastAPI app
  |
  v
Neon PostgreSQL
```

Possible later improvements:

- Add basic limits to prevent URL-creation abuse.
- Run more copies of the API if one server is no longer enough.
- Consider database connection pooling if many requests arrive at once.
- Add a cache for popular links only if measurements show the database needs help.
- Add background processing if click statistics are needed.

These are future options, not parts of the current application.
