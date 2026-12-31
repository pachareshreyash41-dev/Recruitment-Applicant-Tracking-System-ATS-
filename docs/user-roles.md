
# User Roles and Permissions

## 1. Overview

The Recruitment ATS implements Role-Based Access Control (RBAC) to restrict application features according to user responsibilities.

## 2. Administrator

### Responsibilities
- Manage system users.
- Manage departments.
- Configure application settings.
- Monitor recruitment activities.
- Access system-wide analytics.

### Permissions
- Full administrative access.
- User and role management.
- Department management.
- Access to all recruitment records.

## 3. Recruiter

### Responsibilities
- Create and manage job postings.
- Register candidate profiles.
- Review applications.
- Update application statuses.
- Schedule interviews.
- Manage employment offers.

### Permissions
- Create and update jobs.
- Manage candidate profiles.
- Process applications.
- Schedule interviews.
- View recruitment reports.

## 4. Hiring Manager

### Responsibilities
- Review candidates for assigned jobs.
- Evaluate shortlisted applicants.
- Participate in hiring decisions.
- Review interview feedback.

### Permissions
- View assigned job applications.
- Review candidate profiles.
- Submit hiring recommendations.
- Review evaluation scorecards.

## 5. Interviewer

### Responsibilities
- View assigned interviews.
- Review relevant candidate information.
- Conduct interviews.
- Submit candidate evaluations.

### Permissions
- View assigned interview records.
- Access relevant candidate details.
- Submit interview scorecards.
- Provide interview feedback.

## 6. Permission Matrix

| Feature | Admin | Recruiter | Hiring Manager | Interviewer |
|---|---|---|---|---|
| Manage Users | Yes | No | No | No |
| Manage Departments | Yes | Yes | No | No |
| Create Jobs | Yes | Yes | Limited | No |
| Manage Candidates | Yes | Yes | View | Assigned |
| Manage Applications | Yes | Yes | Assigned | No |
| Schedule Interviews | Yes | Yes | Limited | No |
| Submit Evaluations | Yes | Yes | Yes | Yes |
| Manage Offers | Yes | Yes | Review | No |
| View Analytics | Yes | Yes | Limited | No |

## 7. Security Rules

1. Authentication is required for protected application features.
2. Every operation must validate user permissions on the server.
3. Users must not access restricted records by modifying URLs.
4. Interviewers must only access their assigned interviews.
5. Hiring managers must only access authorized recruitment records.
6. Sensitive candidate information must be protected.
7. Administrative actions should be logged.

## 8. Django Implementation

Use Django Groups, Permissions, decorators, and mixins.

Example:

```python
from django.contrib.auth.decorators import (
    login_required,
    permission_required,
)

@login_required
@permission_required("jobs.view_job", raise_exception=True)
def job_list(request):
    # Return jobs the current user is authorized to view.
    ...
```

For class-based views:

```python
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)

class JobListView(LoginRequiredMixin, PermissionRequiredMixin):
    permission_required = "jobs.view_job"
```

## 9. Important Implementation Note

Role names and permissions documented here represent the intended system design.

The actual access rules must match the roles, groups, custom permissions, and queryset restrictions implemented in the Django application.
