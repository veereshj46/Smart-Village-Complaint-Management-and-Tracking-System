  # Smart Village — Frontend Development README

## 1. Purpose

Build the frontend for **Smart Village: Complaint Management and Tracking System**. It is a bilingual (English + Kannada) web application connecting villagers with Gram Panchayat administration.

The frontend is responsible for the user interface and browser-side interactions. It must communicate with the Flask backend through HTTP REST API endpoints. It must never connect directly to MySQL.

## 2. Fixed technology choices

- HTML5
- CSS3
- Vanilla JavaScript (ES6+)
- `fetch()` for API communication
- Browser Geolocation API for optional GPS capture
- Leaflet + OpenStreetMap for displaying complaint locations
- Flask backend API (developed separately)
- MySQL database (accessed only by Flask)

Do not replace this stack with React, Angular, Vue, Node.js, Firebase, or another database unless the project owner explicitly requests it.

## 3. Product context and scope

### User roles

1. **Villager**
   - Register and log in.
   - Submit civic complaints.
   - Upload a photograph.
   - Capture GPS coordinates with permission or enter a manual location.
   - View personal complaints and track their progress.

2. **Admin**
   - View all complaints.
   - Filter by category, status and location.
   - Verify complaints.
   - Assign complaints to staff or a verified authority.
   - Add remarks and update status.
   - View complaint locations and reports.

3. **Staff**
   - View only complaints assigned to them.
   - View complaint description, evidence and location.
   - Add progress remarks and progress/resolution photographs.
   - Recommend a complaint for final resolution.

4. **Public tracking visitor**
   - Enter a complaint ID.
   - View only public-safe tracking information.
   - Must not see phone numbers, account details or private user information.

### Version 1 complaint categories

Use exactly these six categories:
1. Damaged Roads
2. Drinking Water Supply
3. Drainage and Sewage
4. Garbage Collection
5. Streetlight Problems
6. Electricity Problems

The responsible authority depends on jurisdiction and asset ownership. Do not automatically claim that an external department has received a complaint. Admin must verify the authority and assignment.

### Complaint statuses

Use these exact status values consistently:
- `Submitted`
- `Under Review`
- `Assigned`
- `In Progress`
- `Resolved`
- `Rejected`
- `Needs More Information`

Display friendly labels in the interface, but send the agreed status value to the API.

## 4. Required screens

Build responsive pages/components for:

1. Home page
2. Registration
3. Login
4. Villager dashboard
5. New complaint form
6. Complaint submission confirmation
7. Personal complaint list/details
8. Public complaint tracking
9. Admin dashboard
10. Admin complaint details/review/assignment
11. Staff dashboard
12. Staff complaint details/progress update
13. Complaint map
14. Help guide
15. Reports/analytics page for admin

Protect the user experience by showing role-appropriate navigation and pages. Hiding a button is not security; the backend must enforce permissions too.

## 5. Frontend-to-backend communication

### API base URL

Keep the backend base URL in one configuration file, for example:

```javascript
// static/js/api.js
const API_BASE_URL = "http://127.0.0.1:5000/api";
```

Do not scatter URLs across page scripts. Make it easy to change the URL for deployment.

### Request rules

- Use `fetch()` to call Flask endpoints.
- Send JSON for ordinary data.
- Send `FormData` for complaint images and other multipart uploads.
- Do not manually set `Content-Type: application/json` when sending `FormData`; the browser must set the multipart boundary.
- Handle loading, success, validation errors, unauthorized responses and server errors.
- Do not assume a request succeeded until the backend returns a success response.
- Do not generate complaint IDs in JavaScript. The backend generates them.
- Do not store passwords in browser storage.
- Never put database credentials in frontend files.

### Example JSON request

```javascript
const response = await fetch(`${API_BASE_URL}/complaints`, {
  method: "POST",
  credentials: "include",
  body: formData
});

const result = await response.json();

if (!response.ok) {
  throw new Error(result.message || "Complaint submission failed");
}
```

The example assumes a cookie-based session. The backend and frontend teams must agree on the final authentication mechanism before implementation. If cookie sessions are used, configure secure cookie settings and CSRF protection. If token authentication is selected instead, document and implement it consistently; do not mix both approaches.

### Example successful response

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

### Example error response

```json
{
  "success": false,
  "message": "Please provide a valid complaint description",
  "errors": {
    "description": "This field is required"
  }
}
```

## 6. API endpoints the frontend will consume

These are the proposed API contracts. Backend implementation must match them or document an agreed change before frontend integration.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register a villager account |
| POST | `/api/auth/login` | Log in |
| POST | `/api/auth/logout` | Log out |
| GET | `/api/auth/me` | Get current user and role |
| GET | `/api/categories` | Get the six active categories |
| POST | `/api/complaints` | Submit a complaint with optional image and location |
| GET | `/api/complaints/my` | Get logged-in villager's complaints |
| GET | `/api/complaints/{id}` | Get an authorized complaint's details |
| GET | `/api/tracking/{complaint_id}` | Public-safe complaint tracking |
| GET | `/api/admin/complaints` | Admin list with filters |
| PATCH | `/api/admin/complaints/{id}/status` | Admin status update and remarks |
| POST | `/api/admin/complaints/{id}/assign` | Assign complaint |
| GET | `/api/staff/complaints` | Get staff member's assigned complaints |
| POST | `/api/staff/complaints/{id}/updates` | Add progress update and optional image |
| GET | `/api/admin/reports` | Admin statistics |

Query parameters for admin listing may include `status`, `category_id`, `location`, `page` and `per_page`. Confirm exact pagination format with the backend.

## 7. Complaint form fields

The complaint form should collect:

- `category_id` — selected category identifier returned by the API
- `description` — required problem description
- `image` — optional/required according to final project validation decision; support JPG, JPEG and PNG
- `latitude` — optional numeric GPS coordinate
- `longitude` — optional numeric GPS coordinate
- `location_text` — manual location/landmark fallback

GPS behaviour:
1. User clicks **Get My Location**.
2. Browser asks for permission.
3. On success, show coordinates for user confirmation.
4. On denial or failure, allow manual location entry.
5. Never pretend that GPS proves a physical inspection.
6. Geolocation generally requires HTTPS or localhost.

Use `FormData` when sending the image and other complaint fields.

## 8. English and Kannada

Provide an English/Kannada language selector. Use a structured local JavaScript dictionary rather than an automatic translation service.

Translate:
- Navigation and page headings
- Form labels and validation messages
- Complaint categories
- Status labels
- Dashboard labels
- Help guide and instructions
- Confirmation and error messages

Example:

```javascript
const translations = {
  en: {
    submitComplaint: "Submit Complaint",
    trackComplaint: "Track Complaint"
  },
  kn: {
    submitComplaint: "ದೂರು ಸಲ್ಲಿಸಿ",
    trackComplaint: "ದೂರು ಟ್ರ್ಯಾಕ್ ಮಾಡಿ"
  }
};
```

Persist the selected language across pages using an appropriate preference mechanism. Kannada wording should be reviewed by a fluent speaker.

## 9. Maps and images

- Use Leaflet + OpenStreetMap to display complaint markers.
- Only display coordinates returned by the backend and permitted for the current role.
- Do not expose private account information in map popups.
- Render uploaded images using backend-provided authorized image URLs or endpoints.
- Do not assume upload paths are public.
- Show a useful fallback when a photo or coordinate is unavailable.

## 10. Suggested frontend structure

```text
frontend/
├── README_FRONTEND.md
├── index.html
├── login.html
├── register.html
├── villager-dashboard.html
├── complaint-form.html
├── complaint-details.html
├── track.html
├── admin-dashboard.html
├── admin-complaint.html
├── staff-dashboard.html
├── staff-complaint.html
├── help.html
├── reports.html
└── static/
    ├── css/
    │   ├── style.css
    │   ├── responsive.css
    │   └── components.css
    ├── js/
    │   ├── config.js
    │   ├── api.js
    │   ├── auth.js
    │   ├── i18n.js
    │   ├── gps.js
    │   ├── map.js
    │   ├── complaints.js
    │   ├── villager.js
    │   ├── admin.js
    │   └── staff.js
    └── images/
```

The exact structure can be refined, but keep API logic separate from page presentation and avoid putting the entire application in one JavaScript file.

## 11. Frontend acceptance tests

- Registration and login display backend validation errors correctly.
- A villager can submit a complaint and see the backend-generated complaint ID.
- A complaint with a valid image uploads successfully.
- Invalid image types and oversized files show clear errors.
- GPS denial does not block manual location entry.
- A villager sees only their own complaints.
- Public tracking never displays private contact/account details.
- Admin and staff screens call their role-specific APIs.
- Staff can see only assigned complaints.
- English/Kannada switching updates all visible interface text.
- Layout works on mobile and desktop.
- Loading, empty, success and error states are implemented.

## 12. Instructions for AI coding tools

You are implementing only the **frontend** of the existing Smart Village project.

1. Read this entire README and `API_CONTRACT.md` before generating code.
2. Preserve the project name, purpose, six complaint categories, roles, statuses and bilingual requirement.
3. Use only HTML, CSS and vanilla JavaScript.
4. Do not create a second backend or connect directly to MySQL.
5. Use the exact API paths, methods, field names and response shapes in `API_CONTRACT.md`.
6. If an API is not implemented yet, build the frontend integration against the documented contract and clearly mark the dependency. Do not silently invent another endpoint.
7. Create complete, runnable files, not isolated snippets or pseudocode.
8. Keep code modular and comment important beginner-level logic.
9. Do not put secrets, passwords or database credentials in frontend code.
10. After coding, provide the file tree, setup instructions, API dependencies and a test checklist.
11. Do not claim the application is integrated until requests have been tested against the running Flask backend.
12. If a requirement is ambiguous, list the question instead of making a major product decision silently.

## 13. Definition of done

Frontend is complete when all required screens are responsive, bilingual, accessible, connected to the agreed API contract, handle API errors correctly and pass the acceptance tests above.
