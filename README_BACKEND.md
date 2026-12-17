# Smart Village — Backend Development README

## 1. Purpose

Build the Flask backend for **Smart Village: Complaint Management and Tracking System**. The backend is the trusted application layer between the HTML/CSS/JavaScript frontend and the MySQL database.

The backend owns authentication, authorization, validation, complaint ID generation, image handling, assignments, status history, tracking and reports.

## 2. Fixed technology choices

- Python 3.9+
- Flask
- MySQL
- SQLAlchemy (recommended ORM) and a MySQL driver such as PyMySQL or mysqlclient
- Werkzeug password hashing utilities
- Flask-CORS only if frontend/backend are served from different origins
- Server-side file storage for uploaded evidence
- REST-style JSON API

Do not replace Flask or MySQL with Node.js, Firebase, MongoDB or another stack unless explicitly approved.

## 3. Product context

Smart Village allows villagers to report six civic issue categories:

1. Damaged Roads
2. Drinking Water Supply
3. Drainage and Sewage
4. Garbage Collection
5. Streetlight Problems
6. Electricity Problems

Roles:
- `villager`
- `admin`
- `staff`

Public tracking is a restricted read-only capability and must not expose private user information.

Statuses:
- `Submitted`
- `Under Review`
- `Assigned`
- `In Progress`
- `Resolved`
- `Rejected`
- `Needs More Information`

The authority responsible for an issue depends on jurisdiction and asset ownership. The application must allow an administrator to verify and select the responsible authority. Do not automatically state that an external authority has received a complaint unless a real forwarding integration exists.

## 4. Architecture and responsibility

```text
Browser frontend
      |
      | HTTPS / HTTP during localhost development
      | REST requests (JSON or multipart/form-data)
      v
Flask API routes
      |
      v
Authentication + role authorization
      |
      v
Service/business logic
      |
      +------ Image storage
      |
      v
SQLAlchemy / database access
      |
      v
MySQL
      |
      v
JSON response to frontend
```

Frontend must never access MySQL directly. Database credentials must exist only in backend environment configuration.

## 5. Required backend modules

- Authentication and session/token handling
- User registration and profile management
- Role-based access control
- Complaint creation and retrieval
- Category retrieval
- Unique complaint ID generation
- Image validation, storage and authorized retrieval
- GPS coordinate and manual location handling
- Admin verification and assignment
- Staff assignment listing and progress updates
- Status history
- Public-safe tracking
- Admin reports and statistics

## 6. API contract

Implement the endpoints exactly as listed below, or agree on changes with the frontend developer and update `API_CONTRACT.md` before coding against a different contract.

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Register villager |
| POST | `/api/auth/login` | Public | Login |
| POST | `/api/auth/logout` | Authenticated | Logout |
| GET | `/api/auth/me` | Authenticated | Current user |
| GET | `/api/categories` | Public/authenticated | Active categories |
| POST | `/api/complaints` | Villager | Create complaint |
| GET | `/api/complaints/my` | Villager | Own complaints |
| GET | `/api/complaints/{id}` | Authorized | Complaint details |
| GET | `/api/tracking/{complaint_id}` | Public | Public-safe tracking |
| GET | `/api/admin/complaints` | Admin | Filter all complaints |
| PATCH | `/api/admin/complaints/{id}/status` | Admin | Change status |
| POST | `/api/admin/complaints/{id}/assign` | Admin | Assign complaint |
| GET | `/api/staff/complaints` | Staff | Assigned complaints |
| POST | `/api/staff/complaints/{id}/updates` | Assigned staff/admin | Progress update |
| GET | `/api/admin/reports` | Admin | Statistics |

Use `/api/...` as the common prefix. Use JSON responses for ordinary requests and `multipart/form-data` for requests containing images.

## 7. Request and response conventions

### Standard success response

```json
{
  "success": true,
  "message": "Complaint submitted successfully",
  "data": {
    "complaint_id": "SV-2026-0001",
    "status": "Submitted"
  }
}
```

### Standard validation/error response

```json
{
  "success": false,
  "message": "Validation failed",
  "errors": {
    "description": "This field is required"
  }
}
```

Use appropriate HTTP status codes:
- `200` successful read/update
- `201` resource created
- `400` malformed or invalid request
- `401` unauthenticated
- `403` authenticated but forbidden
- `404` resource not found
- `409` conflict, such as duplicate account details
- `413` upload too large
- `415` unsupported media type
- `500` unexpected server error

Never return stack traces, SQL statements, password hashes or secret configuration values to the browser.

## 8. Authentication decision

Choose one authentication strategy and use it consistently throughout the project.

Recommended for a same-origin Flask-rendered or reverse-proxy deployment: secure server-side sessions in HttpOnly cookies, with CSRF protection for state-changing requests.

If frontend and backend run on separate origins during development:
- Configure CORS for the exact frontend origin.
- Allow credentials only when required.
- Use `credentials: "include"` in browser requests for cookie sessions.
- Configure cookie `SameSite`, `Secure` and domain settings appropriately.
- Do not use wildcard CORS origins with credentialed requests.

If the team chooses bearer tokens instead, document token issuance, storage and refresh/revocation policy before implementation. Do not mix cookie and token approaches without a deliberate design.

Registration should create a villager account by default. Admin/staff accounts must be provisioned through a controlled process; public registration must not allow users to choose privileged roles.

## 9. Complaint creation rules

`POST /api/complaints`

Expected multipart fields:
- `category_id` — required
- `description` — required
- `image` — image file, subject to configured project validation
- `latitude` — optional decimal
- `longitude` — optional decimal
- `location_text` — optional manual location/landmark

Backend must:
1. Authenticate the villager.
2. Validate category is active.
3. Validate description and field lengths.
4. Validate latitude and longitude ranges and require both together if either is provided.
5. Validate uploaded file extension, actual content/type and maximum size.
6. Generate a safe random server-side filename; never trust the original filename as a storage path.
7. Store the image in a controlled upload directory or approved object store.
8. Generate the complaint ID on the server.
9. Save complaint and initial `Submitted` status-history record consistently.
10. Return the complaint ID and current status.

Use a database transaction for related database writes. If a file is stored but the database transaction fails, clean up the orphaned file where practical.

Suggested complaint ID format: `SV-YYYY-NNNN`. Ensure uniqueness under concurrent submissions; do not rely only on an unsafe in-memory counter.

## 10. Assignment and status rules

- Only admin can verify and assign complaints.
- Staff can access only complaints assigned to them.
- Admin can update status and add remarks.
- Staff can add progress updates and evidence for their assigned complaints.
- Admin reviews staff recommendations and records final resolution.
- Every status change must create a history record containing complaint, previous status where available, new status, remarks, actor and timestamp.
- Reject or return a complaint with a clear reason.
- Do not allow arbitrary status strings.
- Define and validate allowed status transitions in one service/module.

## 11. Public tracking privacy

`GET /api/tracking/{complaint_id}` must return only public-safe fields, such as:
- Complaint ID
- Category
- General description or a deliberately safe summary
- Submission date
- Current status
- Public-safe status history and remarks
- Resolution update, if available

Never return:
- Phone number
- Email address
- Password/hash
- Private account/profile fields
- Internal staff contact details
- Private admin notes
- Private image URLs or internal filesystem paths

Use a dedicated response serializer/schema for public tracking rather than returning the full complaint model.

## 12. Suggested backend structure

```text
backend/
├── README_BACKEND.md
├── app.py
├── config.py
├── extensions.py
├── requirements.txt
├── .env.example
├── models/
│   ├── user.py
│   ├── complaint.py
│   ├── category.py
│   ├── authority.py
│   ├── assignment.py
│   └── status_history.py
├── routes/
│   ├── auth_routes.py
│   ├── category_routes.py
│   ├── complaint_routes.py
│   ├── tracking_routes.py
│   ├── admin_routes.py
│   └── staff_routes.py
├── services/
│   ├── complaint_service.py
│   ├── assignment_service.py
│   ├── status_service.py
│   └── image_service.py
├── schemas/
│   └── ...
├── utils/
│   ├── decorators.py
│   ├── responses.py
│   └── complaint_id.py
├── migrations/
├── uploads/
└── tests/
```

Keep secrets out of Git. Commit `.env.example`, not `.env`. Add `.env`, virtual environments, local uploads and database dumps to `.gitignore`.

## 13. Configuration and setup

Example `.env.example`:

```env
FLASK_ENV=development
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=mysql+pymysql://username:password@localhost/smart_village
MAX_CONTENT_LENGTH=5242880
UPLOAD_FOLDER=uploads
FRONTEND_ORIGIN=http://127.0.0.1:5500
```

These are example configuration names and a 5 MB example upload limit; confirm the final upload limit with the team. Never commit real credentials.

Typical setup:

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
flask --app app run --debug
```

Database creation and migrations must follow `README_DATABASE.md`. Do not assume tables exist until migrations/schema setup has completed.

## 14. Security requirements

- Hash passwords using a suitable password hashing function; never store plaintext passwords.
- Enforce role permissions on the server for every protected endpoint.
- Validate all input on the server, even if frontend validation exists.
- Use parameterized queries/ORM; do not concatenate user input into SQL.
- Protect cookie-based sessions against CSRF.
- Configure CORS narrowly if needed.
- Limit upload size and verify image content, not just filename.
- Generate safe filenames and prevent path traversal.
- Restrict image access according to role and complaint ownership.
- Use environment variables for secrets.
- Return privacy-filtered tracking data.
- Log important actions without logging passwords, tokens or unnecessary personal data.

## 15. Backend acceptance tests

- Villager registration and login work.
- Public registration cannot create admin/staff accounts.
- Passwords are hashed.
- Villager cannot view another villager's private complaint.
- Complaint creation stores all valid fields and creates an initial history record.
- Complaint IDs remain unique under repeated/concurrent submissions.
- Invalid category, coordinates and images are rejected.
- GPS may be absent when manual location is supplied.
- Admin can verify, assign and update complaints.
- Staff can access only assigned complaints.
- Status changes create history records.
- Public tracking hides private data.
- Reports return correct aggregate counts.
- Database failures return safe errors and do not leave inconsistent complaint/history records.

## 16. Instructions for AI coding tools

You are implementing only the **Flask backend** of the existing Smart Village project.

1. Read this entire README, `README_DATABASE.md` and `API_CONTRACT.md` before writing code.
2. Use Python Flask and MySQL only.
3. Match the documented API methods, paths, field names, status values and JSON response structure.
4. Do not build frontend pages or a second backend.
5. Do not use SQLite as a substitute. The selected project database is MySQL.
6. Implement role authorization on the server, not only in the UI.
7. Use environment variables for configuration and provide `.env.example`.
8. Create complete runnable modules, requirements and setup instructions.
9. Include database migrations or a clearly documented schema initialization process.
10. Include tests for permissions, complaint creation, tracking privacy and status history.
11. Do not invent external government integrations or claim that a complaint is forwarded unless implemented and verified.
12. If a requirement is unclear, list the unresolved decision before making a major assumption.
13. At completion, report implemented endpoints, database dependencies, setup commands, tests run and known gaps.

## 17. Definition of done

Backend is complete when all documented endpoints work, MySQL persistence is reliable, role permissions and privacy rules pass tests, uploads are safely handled, and the frontend can integrate using `API_CONTRACT.md`.
