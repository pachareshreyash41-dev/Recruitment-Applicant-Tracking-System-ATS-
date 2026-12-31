# System Architecture

## 1. Project Overview

The Recruitment Applicant Tracking System (ATS) is a Django-based web application designed to manage recruitment activities, candidates, job postings, applications, interviews, and hiring decisions.

## 2. Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python, Django |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5 |
| Database | PostgreSQL |
| API | Django REST Framework |
| Authentication | Django Authentication |
| Testing | Pytest, Pytest-Django |
| Charts | Chart.js |
| Deployment | Gunicorn, Nginx |
| Static Files | WhiteNoise |

## 3. Architecture Layers

### Presentation Layer
- Django templates
- Bootstrap-based responsive interface
- JavaScript interactions
- Dashboard and analytics visualizations

### Application Layer
- Django views
- Forms and serializers
- Authentication and authorization
- Recruitment workflow management

### Business Logic Layer
- Candidate management
- Job management
- Application processing
- Interview scheduling
- Candidate evaluations
- Offer management
- Notifications and analytics

### Data Layer
- Django ORM
- PostgreSQL database
- Database migrations
- JSON fixtures

## 4. Main Application Modules

| Module | Responsibility |
|---|---|
| Accounts | Authentication and user profiles |
| Core | Shared utilities and permissions |
| Candidates | Candidate profiles and resumes |
| Jobs | Job postings and departments |
| Applications | Application tracking and pipeline |
| Interviews | Interview scheduling |
| Evaluations | Scorecards and hiring decisions |
| Notifications | System notifications |
| Analytics | Recruitment reports |

## 5. Request Lifecycle

1. User opens the application.
2. Django receives the HTTP request.
3. Middleware processes authentication and security.
4. URL routing identifies the appropriate view.
5. The view validates permissions and input.
6. Business logic processes the request.
7. Django ORM communicates with PostgreSQL.
8. The response is rendered using a Django template or returned as JSON.

## 6. Security

- Authentication for protected pages.
- Role-based access control.
- CSRF protection.
- Secure password hashing.
- Server-side form validation.
- Environment-based configuration.
- Permission checks for candidate resumes and recruitment records.

## 7. Architecture Diagram

```text
             USERS
               |
               v
       Django Web Interface
               |
               v
        URL Routing Layer
               |
               v
        Django Views/API
               |
               v
       Business Logic Layer
               |
       +-------+--------+
       |       |        |
       v       v        v
   Accounts  Hiring  Analytics
       |       |        |
       +-------+--------+
               |
               v
          Django ORM
               |
               v
          PostgreSQL