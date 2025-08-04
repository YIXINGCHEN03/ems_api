from django.urls import path
from .views import *

urlpatterns = [
    path('register/', register_user , name='register'),
    path('login/', login_user, name='login'),
    path('token/refresh/', refresh_token, name='token_refresh'),

    path('employees/',get_employee, name='get_employees'),
    path('employees/create/',create_employee, name="create_employee"),
    path('employees/<int:id>/',get_employee_by_id, name="get_employee_by_id"),
    path('employees/<int:id>/delete/',delete_employee, name="delete_employee"),
    path('employees/<int:id>/update/',update_employee, name="update_employee"),

    path('departments/', department_list, name='department-list'),
    path('departments/create/', add_depart, name='create_department'),
    path('departments/<int:id>/', update_department, name='department-detail'),

    # /api/skills/ (GET: list all, POST: create)
    path('skills/', skill_list_create, name='skill-list-create'),

    # /api/skills/1/ (GET: retrieve, PUT: update, DELETE: delete)
    path('skills/<int:pk>/', skill_detail, name='skill-detail'),
]