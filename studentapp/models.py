from django.contrib.auth.models import AbstractUser
from django.db import models

# ====== Custom User Model ======
class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('teacher', 'Teacher'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    # Added email and name fields to CustomUser for convenience (if not already there)
    # If using Django's default AbstractUser, email is already included.
    # Adding 'name' here can simplify lookups, but we rely on the Profile models.

    def __str__(self):
        return f"{self.username} ({self.role})"


# ====== Teacher Model ======
class Teacher(models.Model):
    user = models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='teacher_profile'
        # Removed null=True, blank=True as every Teacher record MUST be linked to a CustomUser upon creation
    )
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    subject = models.CharField(max_length=100)
    qualification = models.CharField(max_length=100)
    experience = models.CharField(max_length=50) # Kept as CharField for text like "5 years"
    specialization = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# ====== Student Model ======
class Student(models.Model):
    user = models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='student_profile'
        # Removed null=True, blank=True as every Student record MUST be linked to a CustomUser upon creation
    )
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    # Foreign Key to Teacher (optional)
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Student Profile Fields (Used by student_home.html)
    course = models.CharField(max_length=100, blank=True, null=True)
    year = models.CharField(max_length=20, blank=True, null=True)

    # Dashboard Stats (Used by student_home.html)
    assignments_count = models.IntegerField(default=0)
    average_grade = models.FloatField(default=0.0)
    attendance_percentage = models.FloatField(default=0.0)

    def __str__(self):
        return self.name