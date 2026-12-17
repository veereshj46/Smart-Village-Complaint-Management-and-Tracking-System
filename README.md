<div align="center">

# 🏡 Smart Village
### Complaint Management and Tracking System

**Report. Track. Resolve.**

A bilingual (English + ಕನ್ನಡ) web platform that connects villagers with Gram Panchayat administration through digital complaint registration, photo evidence, GPS-based location detection and complaint status tracking.

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Frontend](https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20JavaScript-blue)
![Backend](https://img.shields.io/badge/Backend-Python%20Flask-green)
![Database](https://img.shields.io/badge/Database-SQLite%20%7C%20MySQL-blue)
![Language](https://img.shields.io/badge/Language-English%20%7C%20Kannada-orange)
![Type](https://img.shields.io/badge/Type-Academic%20Mini%20Project-lightgrey)

</div>

## 📌 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Objectives](#-objectives)
- [Main Features](#-main-features)
- [Dashboards and User Roles](#-dashboards-and-user-roles)
- [Complaint Categories](#️-complaint-categories)
- [Image Upload and GPS Location](#-image-upload-and-gps-location)
- [Workflow](#-complaint-management-workflow)
- [Status System](#-complaint-status-system)
- [Language Support](#-english-and-kannada-language-support)
- [Application Screens](#️-application-screens)
- [System Architecture](#️-system-architecture)
- [Database Design](#️-database-design)
- [Project Structure](#-project-structure)
- [Tech Stack](#-tech-stack)
- [Installation and Setup](#-installation-and-setup)
- [Security and Privacy](#-security-and-privacy)
- [Testing Plan](#-testing-plan)
- [Roadmap](#️-development-roadmap)
- [Future Enhancements](#-future-enhancements)
- [Limitations](#️-limitations)
- [Expected Outcomes](#-expected-outcomes)
- [Team](#-team)
- [Vision](#-project-vision)

---

## 🔍 Overview

Villagers often struggle to report basic civic problems such as damaged roads, drinking water interruptions, drainage blockages, garbage accumulation, streetlight failures and electricity issues. Traditional complaint handling relies on paper records and repeated visits to the Gram Panchayat office, and villagers rarely get clear updates on progress.

**Smart Village** provides a centralized digital platform where villagers can report problems from a phone or computer. Gram Panchayat administrators verify and assign complaints, and staff update progress with photo evidence. The interface supports **English and Kannada** so local villagers can use it comfortably.

**Villagers can:**
- Register and log in
- Select a civic problem category
- Describe the problem and upload a photograph
- Capture GPS coordinates (with permission) or enter a manual location
- Receive a unique complaint ID
- Track complaint progress

## ❗ Problem Statement

Villagers face difficulty reporting civic problems and tracking their resolution. Existing processes involve physical visits, paper records, limited communication and no centralized tracking. There is no convenient single platform to submit photographic evidence, give precise locations and receive transparent progress updates.

A centralized, bilingual complaint management system is needed to simplify registration, support GPS-based location identification, maintain records, and help administrators monitor village-level civic issues.

## 🎯 Objectives

1. Develop a user-friendly digital complaint registration platform
2. Reduce dependency on paper-based complaint systems
3. Allow villagers to report problems from anywhere
4. Provide image upload for visual evidence
5. Implement GPS-based location detection
6. Generate a unique ID for every complaint
7. Provide complaint status tracking
8. Provide separate dashboards for villagers, administrators and staff
9. Support English and Kannada
10. Maintain centralized complaint records
11. Improve transparency and communication with local administration
12. Help administrators monitor pending, ongoing and resolved complaints

---

## 🚀 Main Features

| Feature | Details |
|---|---|
| **User Authentication** | Registration, secure login/logout, password hashing, role-based access, profile management |
| **Complaint Registration** | Category, description, photo, GPS coordinates, manual location/landmark, unique ID on submit |
| **Unique Complaint ID** | e.g. `SV-2026-0001` |
| **Complaint Tracking** | Track by ID: current status, history, official remarks, progress timeline |
| **Image Evidence** | Upload at registration; admin and assigned staff can view; staff add progress/resolution photos |
| **GPS Location** | Browser Geolocation API, coordinates stored with complaint, shown on map, manual fallback |
| **Bilingual Interface** | English / ಕನ್ನಡ selector, translated labels, categories, statuses, messages and help guide |
| **Reports** | Complaint counts, filters and statistics for administrators |

---

## 👥 Dashboards and User Roles

### 🧑‍🌾 Villager Dashboard
*Report and track personal civic problems.*
- View personal dashboard and submitted complaints
- Register a new complaint (category, photo, GPS)
- Track status and view history
- Receive complaint ID
- Change language and open the help guide

### 🏛️ Admin Dashboard
*Manage and monitor all complaints.*
- View total, pending, in-progress and resolved complaints
- Filter by category, status and location
- Verify complaint information and view images
- View GPS locations on a map
- Assign complaints to staff or a verified authority
- Update status and add remarks
- Monitor staff assignments
- Generate reports and analytics

### 🛠️ Staff Dashboard
*Manage assigned complaints and update work progress.*
- Secure staff login
- View assigned complaints, descriptions and photographs
- View problem location on a map
- Update progress and add remarks
- Upload progress photographs and resolution evidence
- Recommend complaints for final resolution

### 🔎 Public Tracking Page
*Track without exposing private information.*
- Enter complaint ID → view status, submission date, history, remarks and resolution updates
- Private details (phone numbers, account details) are **never** displayed

### Feature Access Matrix

| Feature | Villager | Admin | Staff |
|---|:---:|:---:|:---:|
| Register / login | ✅ | ✅ | ✅ |
| Language switch & help guide | ✅ | ✅ | ✅ |
| Submit complaint | ✅ | – | – |
| Track by complaint ID | ✅ | ✅ | ✅ |
| View all complaints | – | ✅ | – |
| Verify & assign complaints | – | ✅ | – |
| View assigned complaints | – | – | ✅ |
| Add progress updates & evidence | – | ✅ | ✅ |
| Record final resolution | – | ✅ | – |
| Reports & analytics | – | ✅ | – |

---

## 🗂️ Complaint Categories

Version 1 focuses on six village-level civic problems.

| # | Category | Examples | Suggested Authority |
|---|---|---|---|
| 1 | Damaged Roads | Potholes, damaged village roads | Gram Panchayat / RDPR (by jurisdiction) |
| 2 | Drinking Water Supply | Water interruption, pipeline leakage | Gram Panchayat / Rural Water Supply Authority |
| 3 | Drainage and Sewage | Blocked drains, overflowing sewage | Gram Panchayat / Sanitation Authority |
| 4 | Garbage Collection | Missed collection, garbage accumulation | Gram Panchayat / Local Sanitation Service |
| 5 | Streetlight Problems | Streetlights not working | Gram Panchayat or Electricity Authority |
| 6 | Electricity Problems | Power interruptions, network issues | Local ESCOM / Electricity Utility |

> ⚠️ **Important:** The responsible authority depends on asset ownership and jurisdiction. Administrators must verify the correct authority before assigning or forwarding a complaint. A complaint should not be marked as officially assigned to an external authority unless a confirmed contact or forwarding process exists.

---

## 📸 Image Upload and GPS Location

### Image Upload

**Workflow:** open form → select category → capture/select photo → validate → upload → link image path to complaint → admin/staff can view.

**Requirements**
- Accept JPG, JPEG and PNG
- Validate file type and size
- Generate safe server-side filenames
- Store images securely and restrict access to authorized users

### GPS Location

**Workflow:** click **Get My Location** → browser asks permission → JavaScript reads latitude/longitude → coordinates shown for confirmation → submitted with complaint → stored in database.

| Field | Example |
|---|---|
| Latitude | 16.XXXX |
| Longitude | 76.XXXX |
| Location | Near Village School |

*Coordinates are illustrative placeholders.*

**Conditions to keep in mind**
- GPS requires user permission
- Browser geolocation generally requires **HTTPS or localhost**
- Accuracy depends on device and signal
- Manual location entry must be available as a fallback
- Device-reported location is not a verified physical inspection

### Map Integration
Leaflet + OpenStreetMap show complaint markers from GPS coordinates, help admins spot nearby complaints, and help staff find the problem location.

---

## 🔄 Complaint Management Workflow

1. Villager opens the website and selects English or Kannada
2. Registers or logs in → opens Villager Dashboard
3. Selects **Register New Complaint** and chooses a category
4. Enters description, uploads photograph, captures GPS or enters manual location
5. Submits; backend validates and generates a unique complaint ID
6. Complaint is stored in the database
7. Admin views, verifies and assigns it to staff or a verified authority
8. Staff views the assignment, updates progress and uploads evidence
9. Admin reviews the update and records final resolution
10. Villager tracks the complaint using the complaint ID

## 🚦 Complaint Status System

| Status | Description |
|---|---|
| **Submitted** | Complaint successfully registered |
| **Under Review** | Administrator is verifying the complaint |
| **Assigned** | Assigned to staff or configured authority |
| **In Progress** | Work has started |
| **Resolved** | Action reported as completed |
| **Rejected / Needs More Information** | Returned with a clear reason |

Every status change records: complaint ID, previous status, new status, remarks, updated by, and date/time.

---

## 🌐 English and Kannada Language Support

- Language selector in the navigation bar
- Translated menus, dashboards, categories, forms, buttons, validation messages and statuses
- Bilingual help guide
- Selected language persists across pages

A structured JavaScript dictionary is used instead of live translation services:

```javascript
const translations = {
    en: {
        submit_complaint: "Submit Complaint",
        track_complaint: "Track Complaint",
        my_complaints: "My Complaints"
    },
    kn: {
        submit_complaint: "ದೂರು ಸಲ್ಲಿಸಿ",
        track_complaint: "ದೂರು ಟ್ರ್ಯಾಕ್ ಮಾಡಿ",
        my_complaints: "ನನ್ನ ದೂರುಗಳು"
    }
};
```

> Kannada translations should be reviewed by a native speaker.

---

## 🖥️ Application Screens

| # | Screen | Function |
|---|---|---|
| 1 | Home Page | Project introduction and navigation |
| 2 | Registration | Create a new account |
| 3 | Login | Secure authentication |
| 4 | Villager Dashboard | Manage personal complaints |
| 5 | Complaint Form | Register a civic problem |
| 6 | Confirmation Page | Display unique complaint ID |
| 7 | Tracking Page | Track complaint progress |
| 8 | Admin Dashboard | Manage all complaints |
| 9 | Staff Dashboard | Manage assigned complaints |
| 10 | Map View | Display complaint locations |
| 11 | Help Page | How to use the platform |
| 12 | Reports Page | Complaint statistics |

---

## 🏗️ System Architecture

A three-layer web application:

| Layer | Responsibilities |
|---|---|
| **Frontend** | UI, auth forms, dashboards, complaint form, image upload, GPS collection, language switching, tracking |
| **Backend (Flask)** | Authentication, role-based authorization, complaint registration, ID generation, image validation/storage, GPS processing, assignment, status updates, reports |
| **Database** | Users, complaints, categories, GPS coordinates, image references, assignments, status history |

```
        VILLAGER / ADMIN / STAFF
                   │
                   ▼
              FRONTEND
        HTML + CSS + JavaScript
                   │
                   ▼
             FLASK BACKEND
                   │
        ┌──────────┼──────────┐
        ▼          ▼          ▼
      AUTH     COMPLAINT   LOCATION
     MODULE     MODULE      MODULE
        └──────────┼──────────┘
                   ▼
               DATABASE
             SQLite / MySQL
                   │
                   ▼
          RESPONSE TO FRONTEND
```

### Backend Modules

| Module | Responsibility |
|---|---|
| Authentication | Registration and login |
| User Management | Profiles and roles |
| Complaint Management | Register and retrieve complaints |
| Image Management | Validate and store images |
| Location Management | Process GPS coordinates |
| Assignment Management | Assign complaints to staff |
| Status Management | Update complaint progress |
| Tracking | Retrieve complaint history |
| Reports | Generate statistics |

---

## 🗄️ Database Design

### `users`
| Field | Description |
|---|---|
| user_id | Primary key |
| name | User name |
| phone / email | Contact information |
| password_hash | Hashed password |
| role | Villager, Admin or Staff |
| preferred_language | English or Kannada |

### `complaints`
| Field | Description |
|---|---|
| complaint_id | Unique complaint ID |
| user_id | User reference (FK) |
| category_id | Category reference (FK) |
| description | Problem description |
| image_path | Uploaded image location |
| latitude / longitude | GPS coordinates |
| location_text | Manual location description |
| status | Current status |
| created_at / updated_at | Timestamps |

### `categories`
| Field | Description |
|---|---|
| category_id | Primary key |
| category_name_en | English name |
| category_name_kn | Kannada name |
| active | Availability |

### `authorities`
| Field | Description |
|---|---|
| authority_id | Primary key |
| authority_name | Name |
| contact_details | Contact information |
| jurisdiction | Responsible area |
| notes | Additional information |

### `assignments`
| Field | Description |
|---|---|
| assignment_id | Primary key |
| complaint_id | Complaint reference (FK) |
| staff_id / authority_id | Assigned person or authority |
| assigned_by | Admin reference |
| assigned_at | Assignment date |

### `status_history`
| Field | Description |
|---|---|
| history_id | Primary key |
| complaint_id | Complaint reference (FK) |
| status | Updated status |
| remarks | Update description |
| updated_by | User reference |
| updated_at | Timestamp |

### `staff`
| Field | Description |
|---|---|
| staff_id | Primary key |
| name | Staff name |
| contact | Contact information |
| role | Staff role |
| user_id | Login account reference |

### Relationships
- One villager → many complaints
- One complaint → one category
- One complaint → many status history records
- One complaint → assignment records
- One staff member → many assigned complaints

---

## 📁 Project Structure

```
smart-village-complaint-system/
│
├── app.py                    # Flask entry point
├── config.py                 # App configuration
├── requirements.txt          # Python dependencies
├── README.md
│
├── models/                   # Database models
├── routes/                   # auth, complaints, admin, staff, tracking
│
├── templates/                # HTML pages
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── villager_dashboard.html
│   ├── admin_dashboard.html
│   ├── staff_dashboard.html
│   ├── complaint_form.html
│   ├── track.html
│   └── help.html
│
├── static/
│   ├── css/
│   ├── js/                   # i18n.js, gps.js, map.js, forms.js
│   └── uploads/              # complaint and resolution images
│
├── database/
│   └── schema.sql
│
└── docs/                     # report, PPT, screenshots
```

---

## 🧰 Tech Stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | HTML5, CSS3, JavaScript | Pages, forms, responsive layout, language selector, guide |
| Backend | Python Flask | Login, complaints, validation, assignment, status, tracking |
| Database | SQLite or MySQL | Users, complaints, categories, assignments, history |
| Maps / GPS | Geolocation API, Leaflet, OpenStreetMap | Capture and display locations |
| Image Storage | Server-side file storage | Complaint and resolution photos |
| Tools | VS Code, Git, GitHub | Development and version control |

---

## ⚙️ Installation and Setup

> Suggested setup; adjust to your final project files.

**Prerequisites:** Python 3.9+, pip, Git

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/smart-village-complaint-system.git
cd smart-village-complaint-system

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Initialize the database
python init_db.py

# 5. Run the application
flask run
```

Open **http://127.0.0.1:5000** in your browser.

> 📍 GPS detection works on `localhost` or HTTPS. Use HTTPS when deploying.

---

## 🔐 Security and Privacy

- Passwords stored only as secure hashes
- Role-based access control for villager, admin and staff routes
- Server-side input validation
- Image uploads validated by type and size, with safe generated filenames
- Uploaded images accessible only to authorized users
- Public tracking page shows only public-safe information
- Phone numbers and account details restricted to authorized users

---

## 🧪 Testing Plan

| Area | What to verify |
|---|---|
| Language switching | Labels, forms, buttons, errors and statuses switch correctly |
| Six categories | A test complaint for each category saves correctly |
| Complaint ID | Every complaint receives a unique ID |
| Image upload | Valid images accepted; unsupported/oversized files rejected |
| GPS / Location | Coordinates and manual location saved and displayed correctly; fallback works when permission denied |
| Routing | Suggested authority shown; admin can correct it |
| Role access | Villagers cannot open admin/staff pages; staff see only their assignments |
| Status tracking | Latest status and full history visible |
| Mobile usability | Key screens work on a phone-sized display |
| Help guide | First-time tester can follow it in both languages |

---

## 🗓️ Development Roadmap

| Phase | Work |
|---|---|
| 1 – Requirements | Finalize categories, roles, fields, statuses and routing verification |
| 2 – Design | Sketches, navigation, bilingual labels, schema, workflow diagram |
| 3 – Frontend | Home, forms, tracking, login, language selector, help guide |
| 4 – Backend & Database | Flask routes, validation, ID generation, roles, assignment, history |
| 5 – Admin & Staff Modules | Review, assignment, progress and resolution features |
| 6 – Integration & Testing | Connect all modules; test categories, languages, roles, uploads, GPS, tracking |
| 7 – Demo & Documentation | Sample data, demo accounts, screenshots, PPT, final report |

## 🔮 Future Enhancements

- [ ] Android application
- [ ] SMS / email notifications
- [ ] Automatic routing based on verified village boundaries
- [ ] Priority and escalation reminders
- [ ] Interactive complaint map with clustering
- [ ] Analytics on frequently reported problems
- [ ] Integration with government complaint platforms (subject to formal approval)

## ⚠️ Limitations

- Version 1 covers only six complaint categories
- Authority responsibility varies by village and asset ownership
- The system can record and route complaints but cannot ensure an external department receives or acts on them without an official communication channel
- GPS accuracy depends on device and signal; internet access and smartphone familiarity vary
- The platform helps organize complaints but cannot guarantee faster physical repairs

## 🎁 Expected Outcomes

- A digital platform for registering village complaints
- Reduced dependence on paper records
- Better organized complaint data with photo and GPS evidence
- Improved visibility of status and actions
- Easier tracking through mobile phones
- Better communication between villagers and local administration
- Improved accessibility for Kannada-speaking villagers and first-time users
- Greater transparency and accountability

---

## 👨‍💻 Team

| Name | USN |
|---|---|
| Siddaram | 3PD25CS227 |
| Tarun | 3PD25CS211 |
| Veeresh | 3PD25CS219 |
| Sampat | 3PD25CS164 |

**Under the guidance of:** Dr. Anuradha T  
**Department of Computer Science and Engineering, PDA College of Engineering, HKE Society**

---

## 🌱 Project Vision

> Build the website so that a first-time user can understand how to report a problem, save the complaint ID and check progress without needing someone else to explain every step.

---

## 📄 License

Developed for academic purposes. Add a license (e.g., MIT) before publishing if you want others to reuse the code.

<div align="center">

⭐ If you find this project useful, please star the repository!

</div>
