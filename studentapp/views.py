# studentapp/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib.auth import authenticate, login, logout
from .models import Teacher, Student, CustomUser
from .forms import TeacherForm, StudentForm

# ====== PUBLIC LANDING PAGE ======
def landing_page(request):
    return render(request, 'index.html')  # Renders the home page

# ====== LOGIN VIEW ======
def user_login(request):
    error = None
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        role = request.POST['role']
        user = authenticate(request, username=username, password=password)
        if user is not None and user.role == role:
            login(request, user)
            if role == 'student':
                return redirect('student_home')
            else:
                return redirect('teacher_home')
        else:
            error = "Invalid credentials or role!"
    return render(request, 'login.html', {'error': error})

# ====== LOGOUT VIEW ======
@login_required
def user_logout(request):
    logout(request)
    return redirect('login')

# ====== REGISTER VIEW ======
def user_register(request):
    error = None
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        role = request.POST['role']

        if CustomUser.objects.filter(username=username).exists():
            error = "Username already taken!"
        else:
            user = CustomUser.objects.create_user(username=username, password=password, role=role)
            user.save()
            return redirect('login')

    return render(request, 'register.html', {'error': error})

# ====== STUDENT MODULE ======
@login_required
def student_home(request):
    if request.user.role != 'student':
        return HttpResponseForbidden("You are not allowed to access this page.")

    student = Student.objects.filter(email=request.user.email).first()

    # Example dynamic stats
    assignments_count = getattr(student, 'assignments_count', 5)
    grades_percentage = getattr(student, 'average_grade', 88)
    attendance_percentage = getattr(student, 'attendance_percentage', 95)

    # Notifications
    notifications = [
    "Assignment 3 submitted successfully.",
    f"Your {student.teacher.subject} teacher posted new notes." if student and student.teacher else "",
    "Upcoming test on Science next Monday."
]


    return render(request, 'student_home.html', {
        'student': student,
        'assignments_count': assignments_count,
        'grades_percentage': grades_percentage,
        'attendance_percentage': attendance_percentage,
        'notifications': notifications
    })

# ====== STUDENT ADDITIONAL PAGES ======
@login_required
def assignments_view(request):
    if request.user.role != 'student':
        return HttpResponseForbidden("You are not allowed to access this page.")
    student = Student.objects.filter(email=request.user.email).first()
    assignments = ["Assignment 1", "Assignment 2", "Assignment 3"]  # Example
    return render(request, 'assignments.html', {'student': student, 'assignments': assignments})

@login_required
def grades_view(request):
    if request.user.role != 'student':
        return HttpResponseForbidden("You are not allowed to access this page.")
    student = Student.objects.filter(email=request.user.email).first()
    return render(request, 'grades.html', {'student': student})

@login_required
def syllabus_view(request):
    if request.user.role != 'student':
        return HttpResponseForbidden("You are not allowed to access this page.")

    student = Student.objects.filter(email=request.user.email).first()

    if student and student.teacher:
        subject_name = student.teacher.subject
        chapters = ["Chapter 1", "Chapter 2", "Chapter 3"]
    else:
        subject_name = "No teacher assigned"
        chapters = []

    syllabus = {subject_name: chapters}

    return render(request, 'syllabus.html', {
        'student': student,
        'syllabus': syllabus
    })

@login_required
def college_updates_view(request):
    if request.user.role != 'student':
        return HttpResponseForbidden("You are not allowed to access this page.")
    updates = [
        "College fest next month.",
        "Library timings extended.",
        "New course on Data Science introduced."
    ]
    return render(request, 'college_updates.html', {'updates': updates})

# ====== TEACHER MODULE ======
@login_required
def teacher_home(request):
    if request.user.role != 'teacher':
        return HttpResponseForbidden("You are not allowed to access this page.")
    teachers = Teacher.objects.all()
    students = Student.objects.all()
    return render(request, 'teacher_home.html', {'teachers': teachers, 'students': students})

@login_required
def add_teacher(request):
    if request.user.role != 'teacher':
        return HttpResponseForbidden("You are not allowed to access this page.")
    if request.method == "POST":
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('teacher_home')
    else:
        form = TeacherForm()
    return render(request, 'add_teacher.html', {'form': form})

@login_required
def edit_teacher(request, pk):
    if request.user.role != 'teacher':
        return HttpResponseForbidden("You are not allowed to access this page.")
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == "POST":
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            return redirect('teacher_home')
    else:
        form = TeacherForm(instance=teacher)
    return render(request, 'add_teacher.html', {'form': form})

@login_required
def delete_teacher(request, pk):
    if request.user.role != 'teacher':
        return HttpResponseForbidden("You are not allowed to access this page.")
    teacher = get_object_or_404(Teacher, pk=pk)
    teacher.delete()
    return redirect('teacher_home')

@login_required
def add_student(request):
    if request.user.role != 'teacher':
        return HttpResponseForbidden("You are not allowed to access this page.")
    if request.method == "POST":
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('teacher_home')
    else:
        form = StudentForm()
    return render(request, 'add_student.html', {'form': form})

@login_required
def edit_student(request, pk):
    if request.user.role != 'teacher':
        return HttpResponseForbidden("You are not allowed to access this page.")
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('teacher_home')
    else:
        form = StudentForm(instance=student)
    return render(request, 'add_student.html', {'form': form})

@login_required
def delete_student(request, pk):
    if request.user.role != 'teacher':
        return HttpResponseForbidden("You are not allowed to access this page.")
    student = get_object_or_404(Student, pk=pk)
    student.delete()
    return redirect('teacher_home')
