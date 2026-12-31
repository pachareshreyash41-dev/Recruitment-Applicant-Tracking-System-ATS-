# Database Schema

## 1. Overview

The application uses PostgreSQL as its relational database and Django ORM for database operations.

## 2. Main Database Entities

### User
Stores system user information.

| Field | Description |
|---|---|
| id | Primary key |
| username | Login username |
| email | User email |
| password | Hashed password |
| role | User role |
| is_active | Account status |
| date_joined | Registration date |

### Department
Stores organizational departments.

| Field | Description |
|---|---|
| id | Primary key |
| name | Department name |
| description | Department description |
| created_at | Creation timestamp |

### Candidate
Stores applicant information.

| Field | Description |
|---|---|
| id | Primary key |
| first_name | First name |
| last_name | Last name |
| email | Email address |
| phone | Contact number |
| experience_years | Work experience |
| location | Candidate location |
| skills | Candidate skills |
| resume | Resume file |

### Job
Stores available job postings.

| Field | Description |
|---|---|
| id | Primary key |
| title | Job title |
| slug | Unique URL identifier |
| department_id | Department foreign key |
| description | Job description |
| employment_type | Employment type |
| work_mode | Work arrangement |
| salary_min | Minimum salary |
| salary_max | Maximum salary |
| openings | Available positions |
| status | Job status |
| application_deadline | Application deadline |

### Application
Connects candidates with job postings.

| Field | Description |
|---|---|
| id | Primary key |
| candidate_id | Candidate foreign key |
| job_id | Job foreign key |
| status | Application stage |
| source | Application source |
| cover_letter | Cover letter |
| applied_at | Application timestamp |

### Interview
Stores interview scheduling information.

| Field | Description |
|---|---|
| id | Primary key |
| application_id | Application foreign key |
| scheduled_at | Interview date and time |
| duration_minutes | Interview duration |
| interview_type | Interview type |
| location | Interview location |
| status | Interview status |

### Evaluation
Stores interviewer feedback.

| Field | Description |
|---|---|
| id | Primary key |
| application_id | Application foreign key |
| evaluator_id | Evaluator foreign key |
| overall_score | Overall rating |
| technical_score | Technical rating |
| communication_score | Communication rating |
| recommendation | Hiring recommendation |
| comments | Feedback |

### Offer
Stores employment offers.

| Field | Description |
|---|---|
| id | Primary key |
| application_id | Application foreign key |
| salary | Offered salary |
| joining_date | Proposed joining date |
| expiry_date | Offer expiration |
| status | Offer status |

### Notification
Stores notifications for users.

| Field | Description |
|---|---|
| id | Primary key |
| user_id | User foreign key |
| title | Notification title |
| message | Notification content |
| is_read | Read status |
| created_at | Creation timestamp |

## 3. Relationships

- One department can have multiple jobs.
- One candidate can submit multiple applications.
- One job can receive multiple applications.
- One application can have multiple interviews.
- One application can have multiple evaluations.
- One application can have an offer.
- One user can receive multiple notifications.
- One evaluator can submit multiple evaluations.

## 4. Database Design Principles

- Primary keys identify individual records.
- Foreign keys maintain referential integrity.
- Unique constraints prevent duplicate records where required.
- Database indexes improve query performance.
- Django migrations manage schema changes.
- Sensitive information should be protected through access controls.