from django.contrib.auth.models import AbstractUser
from django.db import models

# ====== Custom User Model ======
class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('teacher', 'Teacher'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.username} ({self.role})"

# ====== Teacher Model ======
class Teacher(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    subject = models.CharField(max_length=50)

    def __str__(self):
        return self.name

# ====== Student Model ======
class Student(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    
    # ====== Dashboard Stats ======
    assignments_count = models.IntegerField(default=0)
    average_grade = models.FloatField(default=0.0)
    attendance_percentage = models.FloatField(default=0.0)

    def __str__(self):
        return self.name
