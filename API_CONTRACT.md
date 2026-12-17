# Smart Village — Shared Frontend/Backend API Contract

## 1. Why this document exists

This is the shared agreement between frontend, backend and database work. All teams and AI coding tools must read it before implementation.

**System:** Smart Village — Complaint Management and Tracking System  
**Frontend:** HTML, CSS, vanilla JavaScript  
**Backend:** Python Flask  
**Database:** MySQL

Frontend calls Flask APIs. Flask validates and authorizes requests, accesses MySQL, and returns responses. Frontend never connects directly to MySQL.

## 2. Global rules

- API prefix: `/api`
- Data format: JSON unless a request includes file upload.
- File upload format: `multipart/form-data`.
- Text encoding: UTF-8.
- Use the exact field names and status values below.
- Backend generates complaint IDs.
- Backend enforces authentication and authorization.
- Frontend must display server errors and must not assume success.
- Dates should be returned as ISO 8601 strings with timezone information where possible.
- IDs in URL paths refer to the public complaint ID unless the endpoint explicitly says otherwise.

## 3. Standard response envelope

Success:

```json
{
  "success": true,
  "message": "Request completed",
  "data": {}
}
```

Error:

```json
{
  "success": false,
  "message": "Request could not be completed",
  "errors": {}
}
```

Use HTTP status codes accurately. Do not return stack traces or secrets.

## 4. Authentication

Authentication strategy must be selected before integration. Recommended option: secure Flask server-side session using HttpOnly cookies and CSRF protection for state-changing requests.

If cookie sessions are selected:
- Frontend sends `credentials: "include"`.
- Backend configures allowed CORS origins precisely when cross-origin.
- Backend enables CSRF protection.
- Cookies use suitable `HttpOnly`, `Secure` and `SameSite` settings.

If bearer tokens are selected instead, document the exact header and lifecycle. Do not mix strategies.

### Register

`POST /api/auth/register`

JSON body (final mandatory contact field must be decided by the team):

```json
{
  "name": "Example User",
  "phone": "9000000000",
  "email": "user@example.com",
  "password": "user-supplied-password",
  "preferred_language": "en"
}
```

Public registration always creates a `villager`; client must not send a privileged role.

### Login

`POST /api/auth/login`

```json
{
  "identifier": "user@example.com",
  "password": "user-supplied-password"
}
```

### Current user

`GET /api/auth/me`

Example data:

```json
{
  "success": true,
  "message": "Current user",
  "data": {
    "user_id": 12,
    "name": "Example User",
    "role": "villager",
    "preferred_language": "en"
  }
}
```

## 5. Categories

`GET /api/categories`

Example:

```json
{
  "success": true,
  "message": "Categories",
  "data": [
    {"category_id": 1, "name_en": "Damaged Roads", "name_kn": "ಕನ್ನಡ ಪರಿಶೀಲಿಸಬೇಕು"}
  ]
}
```

The example Kannada value is a placeholder and must be reviewed. The six categories are Damaged Roads, Drinking Water Supply, Drainage and Sewage, Garbage Collection, Streetlight Problems and Electricity Problems.

## 6. Create complaint

`POST /api/complaints`

Access: authenticated villager.

Content type: `multipart/form-data`

Fields:
- `category_id` — required
- `description` — required
- `image` — image file, if supplied
- `latitude` — optional decimal
- `longitude` — optional decimal
- `location_text` — optional text

Rules:
- Coordinates must be supplied together or both omitted.
- If GPS is unavailable, manual location text can be supplied.
- Backend validates category, description, image and coordinate ranges.
- Backend creates complaint ID and initial `Submitted` history record.
- The exact image requirement and max file size must be agreed by the team.

Example success:

```json
{
  "success": true,
  "message": "Complaint submitted successfully",
  "data": {
    "complaint_id": "SV-2026-0001",
    "status": "Submitted",
    "created_at": "2026-12-17T12:00:00Z"
  }
}
```

## 7. Complaint retrieval

- `GET /api/complaints/my` — authenticated villager's own complaints.
- `GET /api/complaints/{complaint_id}` — authorized detailed view.
- `GET /api/admin/complaints` — admin listing with filters.
- `GET /api/staff/complaints` — staff's assigned complaints.

Admin filters may include `status`, `category_id`, `location`, `page`, `per_page`. Backend must document the exact pagination response before frontend implementation.

## 8. Public tracking

`GET /api/tracking/{complaint_id}`

No login required, but response must be privacy-filtered.

Allowed fields may include:
- complaint ID
- category name
- safe complaint summary/description
- submission date
- current status
- public-safe history and remarks
- public-safe resolution update

Never include phone, email, password/hash, account details, private notes, internal staff contact details or private file paths.

## 9. Admin actions

### Assign complaint

`POST /api/admin/complaints/{complaint_id}/assign`

Example JSON:

```json
{
  "staff_id": 21,
  "authority_id": null,
  "notes": "Verified local assignment"
}
```

The team must decide whether staff and authority may both be assigned. Backend validates that selected staff account exists and has role `staff`.

### Update status

`PATCH /api/admin/complaints/{complaint_id}/status`

```json
{
  "status": "Under Review",
  "remarks": "Complaint details are being verified"
}
```

Every status change must be recorded in status history with actor and timestamp.

## 10. Staff progress update

`POST /api/staff/complaints/{complaint_id}/updates`

Content type: `multipart/form-data` if photo is included; otherwise JSON may be accepted if the backend documents both.

Fields:
- `remarks` — progress description
- `image` — optional progress/resolution evidence

Staff may update only complaints assigned to their account. Final resolution is recorded by admin according to the project workflow.

## 11. Status values

Use exactly:
- `Submitted`
- `Under Review`
- `Assigned`
- `In Progress`
- `Resolved`
- `Rejected`
- `Needs More Information`

The backend owns allowed transition validation. Frontend must not invent status values.

## 12. Image handling

- Upload using multipart form data.
- Backend validates actual file type and size.
- Backend generates safe filenames.
- Database stores a controlled reference, not a user-supplied path.
- Backend authorizes image access.
- Frontend displays only URLs/paths explicitly returned by backend.

## 13. GPS and map data

Frontend obtains coordinates using the browser Geolocation API after user permission. It sends `latitude` and `longitude` with the complaint. Backend validates and stores them. Map screens use coordinates returned by authorized API responses.

GPS is device-reported location, not proof of inspection. Manual location remains available.

## 14. CORS and local development

If frontend and backend use different local ports, backend must allow the exact frontend origin. For cookie-based authentication, configure credentialed CORS correctly and use CSRF protection. Do not use wildcard origins with credentials.

The team must record the actual frontend origin and backend base URL in environment/config files. Do not hardcode production secrets or credentials.

## 15. Integration checklist

- [ ] Authentication method selected and documented.
- [ ] Frontend API base URL matches Flask server.
- [ ] CORS/CSRF/session settings tested.
- [ ] Category API returns the six categories.
- [ ] Complaint form field names match backend parser.
- [ ] Multipart image upload works.
- [ ] Backend generates unique complaint ID.
- [ ] Villager list contains only that villager's complaints.
- [ ] Admin APIs reject non-admin users.
- [ ] Staff APIs return only assigned complaints.
- [ ] Public tracking excludes private data.
- [ ] Status changes create history records.
- [ ] GPS and manual location both work.
- [ ] English and Kannada interface labels work independently of database language.
- [ ] Error and loading states are handled.

## 16. AI tool instruction

Read this contract together with the relevant component README. Treat it as the shared source of truth. Do not change endpoint paths, field names, roles, categories, status values or response shapes without explicitly identifying the change and updating all affected components. If the contract leaves a decision open, report it as an open question instead of silently guessing.
