# studentapp/urls.py

from django.urls import path
from . import views

urlpatterns = [
    # ====== PUBLIC LANDING PAGE ======
    path('', views.landing_page, name='landing_page'),

    # ====== LOGIN / LOGOUT / REGISTER ======
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    # This URL now maps to the new, enhanced registration view
    path('register/', views.user_register, name='register'),

    # ====== STUDENT MODULE ======
    path('student/home/', views.student_home, name='student_home'),

    # ====== Student clickable dashboard pages ======
    path('student/assignments/', views.assignments_view, name='assignments'),
    path('student/grades/', views.grades_view, name='grades'),
    path('student/syllabus/', views.syllabus_view, name='syllabus'),
    path('student/college-updates/', views.college_updates_view, name='college_updates'),

    # ====== TEACHER MODULE ======
    # This URL now maps to the new teacher_home view that displays personal data
    path('teacher/home/', views.teacher_home, name='teacher_home'),
    path('teacher/add/', views.add_teacher, name='add_teacher'),
    path('teacher/edit/<int:pk>/', views.edit_teacher, name='edit_teacher'),
    path('teacher/delete/<int:pk>/', views.delete_teacher, name='delete_teacher'),

    # Teacher managing students
    path('teacher/student/add/', views.add_student, name='add_student'),
    path('teacher/student/edit/<int:pk>/', views.edit_student, name='edit_student'),
    path('teacher/student/delete/<int:pk>/', views.delete_student, name='delete_student'),
]