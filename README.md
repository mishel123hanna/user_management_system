
## Quick start
- Create a virtual env and install deps: `pip install -r requirements.txt`
- Copy `.env.example` (or create `.env`) and set:
  - `ENVIRONMENT=development` (auto-creates the SQLite DB on boot)
  - `DATABASE_URL=sqlite:///test.db` (or your DB URL)
  - `JWT_SECRET_KEY=<your-secret>`
  - `JWT_ALGORITHM=HS256`
- Run the app: `uvicorn app.main:app --reload`
- Docs live at `http://localhost:8000/api/v1/docs` (ReDoc at `/api/v1/redoc`).

## Auth flow
1) Register with `/user`  
2) Log in at `/token` to get `access_token`  
3) Send `Authorization: Bearer <access_token>` to protected routes.  
All POST/PATCH bodies expect `application/x-www-form-urlencoded` (or multipart form data).

## Admin test account
- Email: `admin@gmail.com`
- Password: `123qweasdD`
- Ensure your database contains this user with `role=admin` (seed/update manually if your DB starts empty).

## Endpoints
Base URL: `http://localhost:8000`

| Method | Path | Auth | Body (form fields) | Purpose |
| --- | --- | --- | --- | --- |
| POST | `/user` | none | `email`, `name`, `password`, `confirm_password` | Register a new user |
| POST | `/token` | none | `email`, `password` | Obtain JWT access token |
| GET | `/users/me` | bearer | - | Get current user profile |
| PATCH | `/users/me` | bearer | `name?`, `password?`, `confirm_password?` | Update own profile/password |
| DELETE | `/users/me` | bearer | - | Delete own account |
| GET | `/users` | bearer (admin) | - | List all users |
| PATCH | `/users/{user_id}` | bearer (admin) | `role?` (`user`/`admin`), `is_active?` | Update a user (admin) |
| DELETE | `/users/{user_id}` | bearer (admin) | - | Delete a user (admin) |

## Handy examples
Login and capture token:
```bash
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=admin@gmail.com&password=123qweasdD"
```

Call an authenticated route:
```bash
curl http://localhost:8000/users/me \
  -H "Authorization: Bearer <access_token>"
```
