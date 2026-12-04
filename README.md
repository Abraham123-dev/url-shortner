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

The backend requires HTTPS destinations by default. Set `APP_ENV=development`
locally only if you need to create or redirect to HTTP destinations during
development. Set `APP_ENV=production` on Render; the backend also blocks
redirects to previously stored non-HTTPS destinations.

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

## Current limits and risks

- **No rate limit on link creation:** anyone who can reach `POST /urls` can create
  links repeatedly. That can be abused and increase database usage.
- **No link moderation:** requiring HTTPS only encrypts the connection; it
  does not prove a site is legitimate or safe. The app does not currently
  check destinations against a threat-intelligence service or provide a way
  to report and disable harmful links.
- **Database availability affects the API:** creating a link and redirecting
  both need PostgreSQL, so either operation can fail when the database is
  unreachable.
- **A database connection is opened for each operation:** this is simple for
  the MVP, but creating many connections can add delay and run into database
  connection limits as request volume grows.
- **Redirects always query PostgreSQL:** popular links do not have a cache.
- **Database tests are not included yet:** current unit and API tests use fake
  database results. They verify application behavior, but not the real SQL
  against PostgreSQL.
- **Short codes are random and not user-managed:** the service retries
  collisions up to five times, then reports an error.
- **No accounts, link editing, expiration, or click analytics:** these are
  outside the current MVP.

## Recommended next improvements

### Before promoting the public service

1. **Add rate limiting to `POST /urls`.** Start with a modest per-client limit
   and return HTTP `429 Too Many Requests` when it is exceeded. The exact limit
   should be adjusted based on normal use. Since the service has no accounts,
   an IP-based limit is a practical first guard, but it can affect people
   sharing an address and does not stop determined users who change networks.
   When running multiple API instances, use a shared rate-limit store or a
   hosting-layer limit; an in-memory counter on one instance is not shared
   with the others and resets when that instance restarts.
2. **Add a way to report and disable abusive destinations.** URL format
   validation alone cannot determine whether a destination is trustworthy.
   A trusted threat-intelligence check can help, but no check can guarantee
   that every harmful destination will be detected.
3. **Add a real PostgreSQL integration test** using a separate test database
   or Neon branch, never the production database.

### As usage grows

1. **Watch database and API latency and errors** before adding infrastructure.
2. **Use connection pooling** if connection setup or database connection limits
   become a problem. Neon provides pooled connection strings for web
   applications.
3. **Run multiple API instances** only when one instance cannot handle the
   measured request volume. They can share PostgreSQL, but any rate limits
   must also be shared.
4. **Consider caching popular redirects** only if database reads become a
   measured bottleneck. A cache needs a plan for links that are changed or
   disabled.
5. **Add background processing** if click analytics are introduced and
   recording them starts slowing redirects.

Rate limiting is the next recommended protection before wider public use;
pooling, caching, and multiple API instances are later options, not necessary
for the current MVP. OWASP identifies unrestricted resource consumption as an
API risk and recommends limits suited to the operation. See
[OWASP API4:2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/)
and [Neon connection pooling](https://neon.com/docs/connect/connection-pooling).
