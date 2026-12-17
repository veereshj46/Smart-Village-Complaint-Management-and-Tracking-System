# Smart Village — Database Development README

## 1. Purpose

Design and implement the MySQL database for **Smart Village: Complaint Management and Tracking System**.

The database stores users, complaint categories, complaints, authorities, assignments and status history. It is accessed only by the Python Flask backend. The browser frontend must never connect directly to MySQL.

## 2. Fixed technology

- Database: **MySQL**
- Backend access: Python Flask using SQLAlchemy or parameterized SQL
- Schema/migrations: SQL migration files or a documented migration tool
- Character set: `utf8mb4` to support English and Kannada text

Do not silently substitute SQLite, MongoDB or Firebase.

## 3. Core entities

### `users`

Stores login accounts for villagers, admins and staff.

Suggested columns:
- `user_id` — primary key
- `name` — required
- `phone` — optional/required according to the team's registration decision; unique if supplied
- `email` — optional/required according to registration decision; unique if supplied
- `password_hash` — required; never store plaintext password
- `role` — `villager`, `admin` or `staff`
- `preferred_language` — `en` or `kn`
- `is_active` — account enabled/disabled
- `created_at`, `updated_at`

Use a database constraint or application validation to prevent duplicate phone/email values where provided. Decide whether phone or email is mandatory before finalizing registration.

### `categories`

Stores the six supported complaint categories.

Suggested columns:
- `category_id` — primary key
- `category_name_en` — required
- `category_name_kn` — required
- `active` — boolean
- `created_at`

Seed exactly these Version 1 categories:
1. Damaged Roads
2. Drinking Water Supply
3. Drainage and Sewage
4. Garbage Collection
5. Streetlight Problems
6. Electricity Problems

Kannada translations should be reviewed by a fluent speaker. Frontend should retrieve category IDs and labels from `GET /api/categories`; do not hardcode database IDs in JavaScript.

### `complaints`

Stores each submitted civic complaint.

Suggested columns:
- `id` — internal primary key
- `complaint_id` — public unique identifier, e.g. `SV-2026-0001`
- `user_id` — foreign key to `users.user_id`
- `category_id` — foreign key to `categories.category_id`
- `description` — required text
- `image_path` — nullable controlled storage reference
- `latitude` — nullable decimal
- `longitude` — nullable decimal
- `location_text` — nullable manual location/landmark
- `status` — current allowed status
- `created_at`, `updated_at`

Constraints:
- `complaint_id` must be unique.
- Latitude must be between -90 and 90.
- Longitude must be between -180 and 180.
- If one coordinate is supplied, require the other too.
- `user_id` and `category_id` must reference valid records.
- Do not store image binary data in this table unless there is a deliberate design decision; normally store a controlled file reference.

### `authorities`

Stores known responsible authorities for administrative reference.

Suggested columns:
- `authority_id` — primary key
- `authority_name` — required
- `contact_details` — nullable and access-restricted
- `jurisdiction` — nullable
- `notes` — nullable
- `is_active` — boolean

Authority responsibility depends on jurisdiction and asset ownership. This table is a reference for admin verification, not proof that an external authority has received a complaint.

### `assignments`

Records complaint assignment.

Suggested columns:
- `assignment_id` — primary key
- `complaint_id` — foreign key to complaints internal primary key
- `staff_id` — nullable foreign key to the staff user's account
- `authority_id` — nullable foreign key to authorities
- `assigned_by` — admin user foreign key
- `assigned_at` — timestamp
- `notes` — nullable

Define whether an assignment can target a staff member, an authority, or both. Validate this rule in the backend and database where practical. Keep assignment history if reassignment must be audited; do not overwrite past assignment records without an agreed audit design.

### `status_history`

Stores every complaint status change and progress remark.

Suggested columns:
- `history_id` — primary key
- `complaint_id` — foreign key to complaints internal primary key
- `previous_status` — nullable for initial submission
- `status` — new status
- `remarks` — nullable text
- `updated_by` — user foreign key
- `updated_at` — timestamp

When a complaint is first created, insert its complaint row and initial history row (`Submitted`) in the same database transaction.

### `staff`

The main README describes a separate staff table, but a staff member also has a login account in `users`. To avoid duplicated identity data, the recommended design is to use `users` with `role='staff'` as the staff account and add a separate `staff_profiles` table only if extra staff-specific fields are needed.

If using a separate profile table, suggested fields:
- `staff_profile_id` — primary key
- `user_id` — unique foreign key to `users.user_id`
- `staff_designation` — nullable
- `department` — nullable

Do not create two independent login identities for one staff member.

## 4. Relationships

- One villager user can submit many complaints.
- One category can be associated with many complaints.
- One complaint can have many status-history records.
- One complaint can have assignment records over time.
- One staff user can receive many assignments.
- One admin user can create many assignments and status updates.
- One authority can be associated with many assignments.

## 5. Relationship diagram

```text
USERS
  | 1
  |------< COMPLAINTS >------1 CATEGORIES
                 |
                 | 1
                 |------< STATUS_HISTORY >------1 USERS (updated_by)
                 |
                 | 1
                 |------< ASSIGNMENTS >---------1 USERS (staff_id)
                              |
                              +------------------1 AUTHORITIES
                              |
                              +------------------1 USERS (assigned_by)
```

The same `users` table is referenced for different roles (owner, staff assignee, admin actor). Use clearly named foreign-key constraints.

## 6. Indexes and constraints

Recommended:
- Unique index on `users.phone` if phone is unique and supplied.
- Unique index on `users.email` if email is unique and supplied.
- Unique index on `complaints.complaint_id`.
- Index on `complaints.user_id`.
- Index on `complaints.category_id`.
- Index on `complaints.status`.
- Index on `complaints.created_at`.
- Composite index on `status_history.complaint_id, status_history.updated_at`.
- Index on `assignments.staff_id`.
- Index on `assignments.complaint_id`.

Use InnoDB for foreign keys and transactions. Use `utf8mb4` character set and a suitable Unicode collation.

## 7. Status values

Use these exact values consistently across database, backend and frontend:
- `Submitted`
- `Under Review`
- `Assigned`
- `In Progress`
- `Resolved`
- `Rejected`
- `Needs More Information`

The backend must validate permitted status transitions. A database enum or lookup table can enforce allowed values, but application transition rules are still required.

## 8. Complaint ID generation

Suggested visible format: `SV-YYYY-NNNN`.

Requirements:
- Generate IDs on the backend, not in browser JavaScript.
- Enforce a unique database constraint.
- Ensure simultaneous submissions cannot produce duplicate IDs.
- Prefer a robust sequence/counter table with transaction/locking or another concurrency-safe approach.
- Do not assume an in-memory Python counter is safe.

## 9. Image storage

Store image files in controlled server-side storage, not as public arbitrary paths.

Database stores only a safe reference such as a generated storage key or relative path. Backend must authorize every image retrieval. Never expose server filesystem paths or allow a user to choose a path.

## 10. Suggested database files

```text
database/
├── README_DATABASE.md
├── schema.sql
├── seed_categories.sql
├── migrations/
│   └── ...
└── diagrams/
    └── er-diagram.png
```

If SQLAlchemy migrations are used, keep migration files in the backend migration directory and document that choice. Avoid maintaining conflicting independent schemas.

## 11. Setup expectations

Create the MySQL database using `utf8mb4`, create a least-privilege application user, and configure the backend connection through environment variables.

Example conceptual SQL:

```sql
CREATE DATABASE smart_village
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

Do not put real database passwords in SQL files committed to GitHub. Do not use the MySQL root account as the application's runtime account.

The backend team owns applying migrations/schema initialization. Frontend developers do not run SQL or connect to the database.

## 12. Database acceptance tests

- Schema initializes successfully on MySQL.
- Kannada text can be inserted and retrieved without corruption.
- Foreign keys reject invalid references.
- Duplicate complaint IDs are rejected.
- Complaint and initial status history are created atomically.
- Invalid coordinates are rejected.
- Category seed data contains all six agreed categories.
- Status history preserves earlier updates.
- Queries for villager complaints, staff assignments and admin filters are indexed appropriately.
- Application credentials have only the permissions required by the app.

## 13. Instructions for AI coding tools

You are implementing only the **MySQL database schema and database documentation** for Smart Village.

1. Read this entire README and `API_CONTRACT.md`.
2. Use MySQL with `utf8mb4` and InnoDB.
3. Create schema/migrations for the documented entities and relationships.
4. Keep the six complaint categories, three roles and status values exactly consistent.
5. Use foreign keys, unique constraints, appropriate indexes and timestamps.
6. Make complaint ID uniqueness safe under concurrent requests; do not generate IDs in frontend code.
7. Keep password hashes only; never create a plaintext password column.
8. Do not create a second independent staff login identity if staff accounts already live in `users`.
9. Do not store real credentials in committed files.
10. Provide schema, seed data, migration/setup instructions and example queries.
11. Explain any design decision that cannot be determined from this README rather than silently inventing a requirement.
12. Test schema creation, relationships, uniqueness and Kannada text support against MySQL, not SQLite.

## 14. Definition of done

Database is complete when the MySQL schema and migrations initialize cleanly, relationships and constraints work, all required entities are represented, category seed data is available, and Flask can reliably perform the documented application operations.
