# Smart Village backend — setup
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # fill SECRET_KEY and DATABASE_URL
# create the empty MySQL database first:  CREATE DATABASE smart_village CHARACTER SET utf8mb4;
flask --app app init-db                               # creates tables + seeds the six categories
flask --app app create-user --role admin              # prompts for name, phone, password
flask --app app create-user --role staff
flask --app app run --debug                           # http://localhost:5000
```
Tests (use a throwaway MySQL database, tables are dropped): `TEST_DATABASE_URL=mysql+pymysql://user:pw@localhost/sv_test pytest`

## Contract used (matches the frontend)
All responses: `{success, message, data | errors}`. Cookie session + CSRF header `X-CSRF-Token` (token from `/auth/me`; login/register exempt).
- `/auth/me` → `{id,name,role,csrf_token}`; categories → `[{id,name}]`; lists → plain arrays (admin list takes `status, category_id, location, page, per_page`).
- Complaint: `id, complaint_id, category_id, category_name, status, description, location_text, latitude, longitude, image_url, created_at, updates[]` (admin also gets `authority, assigned_to, reporter_name`).
- Tracking: `complaint_id, category_name, status, created_at, updates[{status,remarks,created_at}]` only.
- Assign body `{staff_id, authority?, remarks?}`; staff update multipart `remarks, image?, recommend_resolution?`.
- **Added endpoints** (images need authorization): `GET /api/complaints/{id}/image`, `GET /api/history/{id}/image`.
## Behaviour decisions to confirm
- Admin remarks on a status change are **public**; assignment notes and staff updates are internal.
- Assigning requires status Under Review (admin verifies first); first staff update moves Assigned → In Progress.
- Phone numbers are the login ID (10–14 digits). Upload limit 5 MB (JPG/PNG).
## Known gaps
No Flask-Migrate migrations (schema via `init-db`; `README_DATABASE.md` was not provided, so tables are my own design); no login rate limiting; MySQL tests not run in my environment.
