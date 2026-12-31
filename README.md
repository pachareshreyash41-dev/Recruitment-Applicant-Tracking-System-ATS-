RECRUITMENT APPLICANT TRACKING SYSTEM (ATS)

1. PROJECT TITLE

Recruitment Applicant Tracking System (ATS)

2. DESCRIPTION

A Django-based Recruitment Applicant Tracking System designed to simplify and streamline the recruitment process. It helps recruiters manage job postings, candidate profiles, applications, interview scheduling, candidate evaluations, notifications, and recruitment analytics through a centralized platform.

3. BADGES

Python 3.11+
Django 5.2
SQLite / PostgreSQL
Pytest
MIT License

4. INSTALLATION

Prerequisites:
- Python 3.11 or newer
- Git
- Visual Studio Code
- PostgreSQL (optional)
- Docker Desktop (optional)

Step 1: Clone the repository.

git clone YOUR_REPOSITORY_URL

Step 2: Navigate to the project directory.

cd Recruitment-Applicant-Tracking-System

Step 3: Create a virtual environment.

py -3.11 -m venv .venv

Step 4: Activate the virtual environment.

.venv\Scripts\activate

Step 5: Upgrade pip.

python -m pip install --upgrade pip

Step 6: Install dependencies.

pip install -r requirements/test.txt

pip install django-environ==0.12.0

Step 7: Create the environment file.

copy .env.example .env

Step 8: Apply database migrations.

python manage.py migrate

Step 9: Create an administrator account.

python manage.py createsuperuser

Step 10: Run the development server.

python manage.py runserver

Open the application:
http://127.0.0.1:8000/

5. USAGE

1. Start the Django development server.
2. Log in using your registered credentials.
3. Access the recruitment dashboard.
4. Create and manage job postings.
5. Add candidate profiles and upload resumes.
6. Track candidate applications and recruitment stages.
7. Schedule candidate interviews.
8. Record interview feedback and evaluations.
9. Manage notifications.
10. View recruitment analytics and export reports.

Django Admin Panel:
http://127.0.0.1:8000/admin/

6. FEATURES

- User Authentication and Role-Based Access Control
- Candidate Profile Management
- Resume Upload and Validation
- Job Posting and Management
- Application Tracking System
- Interview Scheduling and Management
- Candidate Evaluation and Feedback
- Interviewer Assignment
- Recruitment Notifications
- Recruitment Analytics and Reporting
- CSV Report Export
- Automated Testing Using Pytest
- Docker Deployment Support

7. CONFIGURATION

The application uses environment variables for managing project settings.

Create a .env file and configure:

DJANGO_SETTINGS_MODULE=config.settings.development
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DJANGO_TIME_ZONE=Asia/Kolkata

EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=noreply@example.com

SITE_URL=http://127.0.0.1:8000

For PostgreSQL, configure:

DATABASE_URL=postgres://postgres:your_password@localhost:5432/recruitment_ats

Generate a secure Django secret key using:

python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

Important:
- Never upload your .env file to GitHub.
- Keep secret keys and database credentials private.
- Use production settings for deployment.
- SQLite is used when DATABASE_URL is not configured.

8. CONTRIBUTING

Contributions and suggestions are welcome.

Steps to contribute:

1. Fork the repository.
2. Create a new feature branch.

git checkout -b feature/your-feature-name

3. Make your changes.
4. Add or update automated tests.
5. Run the application checks.

python manage.py check

6. Run automated tests.

pytest apps/ tests/ -v --ds=config.settings.test

7. Commit your changes.

git add .
git commit -m "Describe your changes"

8. Push your branch.

git push origin feature/your-feature-name

9. Submit a Pull Request.

9. AUTHOR

Shreyash Pachare

GitHub:
https://github.com/pachareshreyash41-dev

10. ACKNOWLEDGEMENTS

- Python – Programming Language
- Django – Web Development Framework
- Django REST Framework – API Development Toolkit
- SQLite – Database Management
- PostgreSQL – Relational Database
- Pytest – Automated Testing Framework
- ReportLab – PDF Generation
- OpenPyXL – Excel Processing
- WhiteNoise – Static File Management
- Shields.io – Project Badges

Thanks to the open-source community for providing valuable tools, libraries, and resources used in this project.

PROJECT TYPE:
Enterprise-Level Python and Django Web Application.

LICENSE:
MIT License.

Tree Directory:
Recruitment-Applicant-Tracking-System/
│
├── config/
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── development.py
│   │   ├── production.py
│   │   └── test.py
│   ├── __init__.py                     
│   ├── asgi.py
│   ├── celery.py
│   ├── urls.py
│   └── wsgi.py     
│
├── apps/    
│   ├── __init__.py
│   │
│   ├── core/                       
│   │   ├── management/
│   │   │   ├── commands/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── create_roles.py
│   │   │   │   └── seed_data.py
│   │   │   └── __init__.py
│   │   ├── templatetags/
│   │   │   ├── __init__.py
│   │   │   └── core_tags.py
│   │   ├── tests/
│   │   │   ├── __init__.py
│   │   │   ├── test_mixins.py
│   │   │   ├── test_models.py
│   │   │   ├── test_permissions.py
│   │   │   └── test_utils.py
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── constants.py
│   │   ├── middleware.py
│   │   ├── mixins.py
│   │   ├── models.py               
│   │   ├── permissions.py
│   │   ├── urls.py
│   │   ├── utils.py
│   │   ├── validators.py
│   │   └── views.py
│   │
│   ├── accounts/                     
│   │   ├── migrations/
│   │   │   └── __init__.py
│   │   ├── tests/
│   │   │   ├── __init__.py
│   │   │   ├── test_models.py
│   │   │   ├── test_services.py
│   │   │   └── test_views.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── managers.py
│   │   ├── models.py                  
│   │   ├── services.py
│   │   ├── signals.py
│   │   ├── urls.py
│   │   └── views.py
│   │
│   ├── candidates/               
│   │   ├── migrations/
│   │   │   └── __init__.py
│   │   ├── tests/
│   │   │   ├── __init__.py
│   │   │   ├── test_models.py
│   │   │   ├── test_services.py
│   │   │   ├── test_tasks.py
│   │   │   └── test_views.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── filters.py
│   │   ├── forms.py
│   │   ├── models.py                   
│   │   ├── services.py
│   │   ├── tasks.py                 
│   │   ├── urls.py
│   │   ├── validators.py              
│   │   └── views.py
│   │
│   ├── jobs/                         
│   │   ├── migrations/
│   │   │   └── __init__.py
│   │   ├── tests/
│   │   │   ├── __init__.py
│   │   │   ├── test_models.py
│   │   │   ├── test_services.py
│   │   │   └── test_views.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── filters.py
│   │   ├── forms.py
│   │   ├── models.py                  
│   │   ├── services.py
│   │   ├── urls.py
│   │   └── views.py
│   │
│   ├── applications/             
│   │   ├── migrations/
│   │   │   └── __init__.py
│   │   ├── tests/
│   │   │   ├── __init__.py
│   │   │   ├── test_models.py
│   │   │   ├── test_services.py
│   │   │   └── test_views.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── filters.py
│   │   ├── forms.py
│   │   ├── models.py                   
│   │   ├── services.py
│   │   ├── signals.py                 
│   │   ├── urls.py
│   │   └── views.py
│   │
│   ├── interviews/                     
│   │   ├── migrations/
│   │   │   └── __init__.py
│   │   ├── tests/
│   │   │   ├── __init__.py
│   │   │   ├── test_models.py
│   │   │   ├── test_services.py
│   │   │   ├── test_tasks.py
│   │   │   └── test_views.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py                   
│   │   ├── services.py
│   │   ├── tasks.py                    
│   │   ├── urls.py
│   │   └── views.py
│   │
│   ├── evaluations/                   
│   │   ├── migrations/
│   │   │   └── __init__.py
│   │   ├── tests/
│   │   │   ├── __init__.py
│   │   │   ├── test_models.py
│   │   │   ├── test_services.py
│   │   │   └── test_views.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py                 
│   │   ├── services.py
│   │   ├── urls.py
│   │   └── views.py
│   │
│   ├── notifications/               
│   │   ├── migrations/
│   │   │   └── __init__.py
│   │   ├── tests/
│   │   │   ├── __init__.py
│   │   │   ├── test_models.py
│   │   │   ├── test_services.py
│   │   │   ├── test_tasks.py
│   │   │   └── test_views.py
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── context_processors.py       
│   │   ├── forms.py
│   │   ├── models.py                   
│   │   ├── services.py
│   │   ├── signals.py
│   │   ├── tasks.py                   
│   │   ├── urls.py
│   │   └── views.py
│   │
│   └── analytics/                   
│       ├── migrations/
│       │   └── __init__.py
│       ├── tests/
│       │   ├── __init__.py
│       │   ├── test_models.py
│       │   ├── test_services.py
│       │   └── test_views.py
│       ├── __init__.py
│       ├── admin.py
│       ├── apps.py
│       ├── forms.py
│       ├── models.py                  
│       ├── reports.py                  
│       ├── services.py
│       ├── urls.py
│       └── views.py
│
├── templates/
│   ├── partials/ 
│   │   ├── _footer.html
│   │   ├── _form_field.html
│   │   ├── _messages.html
│   │   ├── _navbar.html
│   │   ├── _pagination.html
│   │   └── _sidebar.html
│   ├── errors/ 
│   │   ├── 400.html
│   │   ├── 403.html
│   │   ├── 404.html
│   │   └── 500.html
│   ├── emails/ 
│   │   ├── application_received.html
│   │   ├── application_rejected.html
│   │   ├── application_status_update.html
│   │   ├── base_email.html
│   │   ├── interview_invitation.html
│   │   ├── interview_reminder.html
│   │   └── offer_letter.html
│   ├── dashboard/  
│   │   ├── admin_dashboard.html
│   │   ├── hiring_manager_dashboard.html
│   │   ├── index.html
│   │   └── recruiter_dashboard.html
│   ├── accounts/ 
│   │   ├── login.html
│   │   ├── password_change.html
│   │   ├── password_reset_complete.html
│   │   ├── password_reset_confirm.html
│   │   ├── password_reset_done.html
│   │   ├── password_reset_form.html
│   │   ├── profile.html
│   │   ├── profile_edit.html
│   │   ├── register.html
│   │   ├── user_form.html
│   │   └── user_list.html
│   ├── candidates/  
│   │   ├── candidate_confirm_delete.html
│   │   ├── candidate_detail.html
│   │   ├── candidate_form.html
│   │   ├── candidate_list.html
│   │   └── resume_upload.html
│   ├── jobs/ 
│   │   ├── department_form.html
│   │   ├── department_list.html
│   │   ├── job_confirm_delete.html
│   │   ├── job_detail.html
│   │   ├── job_form.html
│   │   └── job_list.html
│   ├── applications/
│   │   ├── application_detail.html
│   │   ├── application_form.html
│   │   ├── application_list.html
│   │   ├── pipeline_board.html
│   │   └── status_update_form.html
│   ├── interviews/  
│   │   ├── interview_calendar.html
│   │   ├── interview_cancel_confirm.html
│   │   ├── interview_detail.html
│   │   ├── interview_form.html
│   │   └── interview_list.html
│   ├── evaluations/ 
│   │   ├── evaluation_detail.html
│   │   ├── evaluation_form.html
│   │   ├── evaluation_list.html
│   │   ├── offer_detail.html
│   │   ├── offer_form.html
│   │   └── scorecard_form.html
│   ├── notifications/ 
│   │   ├── notification_list.html
│   │   └── notification_preferences.html
│   ├── analytics/  
│   │   ├── hiring_funnel.html
│   │   ├── report_export.html
│   │   ├── report_overview.html
│   │   ├── source_effectiveness.html
│   │   └── time_to_hire.html
│   └── base.html
│
├── static/ 
│   ├── css/
│   │   ├── base.css
│   │   ├── dashboard.css
│   │   ├── forms.css
│   │   └── pipeline.css
│   ├── js/  
│   │   ├── charts.js
│   │   ├── interview_calendar.js
│   │   ├── main.js
│   │   └── pipeline_board.js
│   └── images/ 
│       ├── default_avatar.png
│       ├── favicon.ico
│       └── logo.png
│
├── staticfiles/                      
│   └── .gitkeep
│
├── media/                             
│   ├── resumes/
│   │   └── .gitkeep
│   ├── avatars/
│   │   └── .gitkeep
│   ├── offer_letters/
│   │   └── .gitkeep
│   └── .gitkeep
│
├── logs/                              
│   └── .gitkeep
│
├── tests/                     
│   ├── integration/
│   │   ├── __init__.py
│   │   ├── test_application_flow.py
│   │   ├── test_hiring_pipeline.py
│   │   ├── test_interview_scheduling.py
│   │   └── test_permissions.py
│   ├── __init__.py
│   ├── conftest.py
│   └── factories.py
│
├── requirements/ 
│   ├── base.txt
│   ├── development.txt
│   ├── production.txt
│   └── test.txt
│
├── fixtures/ 
│   ├── departments.json
│   ├── pipeline_stages.json
│   ├── roles.json
│   ├── sample_candidates.json
│   └── sample_jobs.json
│
├── docs/    
│   ├── architecture.md
│   ├── database-schema.md
│   ├── deployment.md
│   ├── er-diagram.png
│   ├── setup.md
│   └── user-roles.md
│
├── scripts/ 
│   ├── backup_db.sh
│   ├── deploy.sh
│   ├── entrypoint.sh
│   └── wait_for_db.sh
│
├── .github/ 
│   └── workflows/
│       └── ci.yml
│
├── .dockerignore
├── .editorconfig
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── docker-compose.yml
├── Dockerfile
├── LICENSE
├── Makefile
├── manage.py
├── pyproject.toml                     
├── pytest.ini
└── README.md
