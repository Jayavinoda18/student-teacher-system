# studentapp/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib.auth import authenticate, login, logout
from .models import Teacher, Student, CustomUser
from .forms import TeacherForm, StudentForm # Keep your forms if you need 'add/edit' functionality

# ====== PUBLIC LANDING PAGE ======
def landing_page(request):
    return render(request, 'index.html') 

# ====== LOGIN VIEW ======
def user_login(request):
    error = None
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        role = request.POST.get('role') 
        
        user = authenticate(request, username=username, password=password)
        
        # Check if user exists AND if the provided role matches the user's stored role
        if user is not None and user.role == role:
            login(request, user)
            if role == 'student':
                return redirect('student_home')
            else:
                return redirect('teacher_home')
        else:
            # Check for generic invalid credentials, or role mismatch if user is found
            error = "Invalid credentials or role mismatch!"
            
    return render(request, 'login.html', {'error': error})

# ====== LOGOUT VIEW ======
@login_required
def user_logout(request):
    logout(request)
    # Redirect to the landing page or login page
    return redirect('landing_page') 

# ----------------------------------------------------------------------
# ====== UPDATED REGISTER VIEW (Handles Profile Creation) ======
# ----------------------------------------------------------------------
def user_register(request):
    if request.method == 'POST':
        username = request.POST['username']
        pass1 = request.POST['password']
        email = request.POST.get('email', '') # Get email from new form
        name = request.POST.get('name', '')   # Get full name from new form
        role = request.POST['role']

        # 1. Check if username already exists
        if CustomUser.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username already exists.'})
        
        # 2. Create the CustomUser
        user = CustomUser.objects.create_user(username=username, password=pass1, role=role, email=email)
        
        # 3. Create the profile based on role
        if role == 'teacher':
            Teacher.objects.create(
                user=user,
                name=name,
                email=email,
                subject=request.POST.get('subject'),
                qualification=request.POST.get('qualification'),
                experience=request.POST.get('experience'),
                specialization=request.POST.get('specialization')
            )
        elif role == 'student':
            # 🎯 CHANGES MADE HERE: Fetching and saving 'course' and 'year'
            Student.objects.create(
                user=user,
                name=name,
                email=email,
                course=request.POST.get('course'),  # <-- NEW: Get Course
                year=request.POST.get('year')      # <-- NEW: Get Year
            )

        # 4. Log the new user in and redirect
        login(request, user)
        if role == 'teacher':
            return redirect('teacher_home')
        else:
            return redirect('student_home')

    return render(request, 'register.html')


# ----------------------------------------------------------------------
# ====== FINAL UPDATED STUDENT HOME VIEW (Pulls Specific Student Data) ======
# ----------------------------------------------------------------------
@login_required
def student_home(request):
    if request.user.role != 'student':
        # Redirect non-students to the teacher dashboard
        return redirect('teacher_home')

    try:
        # 🎯 KEY CHANGE: Get the SPECIFIC student profile for the logged-in user
        student = request.user.student_profile
    except Student.DoesNotExist:
        # Log out if user exists but profile somehow doesn't
        logout(request)
        return redirect('login') 

    # Collect Dashboard Stats (using actual model fields from the 'student' object)
    # Using getattr for safety, but accessing properties on the student object is the goal
    # Note: These values come directly from the Student model fields now.
    assignments_count = getattr(student, 'assignments_count', 5)
    grades_percentage = getattr(student, 'average_grade', 88.0) # Use .0 for FloatField consistency
    attendance_percentage = getattr(student, 'attendance_percentage', 95.0)

    # Prepare Notifications
    notifications = [
        "Assignment 3 submitted successfully.",
        # Safety check: Only show teacher details if a teacher is assigned
        f"Your teacher, {student.teacher.name}, posted new notes on {student.teacher.subject}." if student.teacher else "No teacher assigned yet.",
        "Upcoming test on Science next Monday."
    ]

    context = {
        'student': student,  # The specific logged-in student object
        'assignments_count': assignments_count,
        'grades_percentage': grades_percentage,
        'attendance_percentage': attendance_percentage,
        'notifications': notifications
    }

    return render(request, 'student_home.html', context)


# ====== STUDENT ADDITIONAL PAGES (Updated to use request.user.student_profile for consistency) ======
@login_required
def assignments_view(request):
    if request.user.role != 'student':
        return HttpResponseForbidden("You are not allowed to access this page.")
    # Using the direct profile link
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        student = None
    assignments = ["Assignment 1", "Assignment 2", "Assignment 3"] 
    return render(request, 'assignments.html', {'student': student, 'assignments': assignments})

@login_required
def grades_view(request):
    if request.user.role != 'student':
        return HttpResponseForbidden("You are not allowed to access this page.")
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        student = None
    return render(request, 'grades.html', {'student': student})

@login_required
def syllabus_view(request):
    if request.user.role != 'student':
        return HttpResponseForbidden("You are not allowed to access this page.")

    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        student = None
        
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

# ----------------------------------------------------------------------
# ====== TEACHER MODULE (Remains fully updated from previous step) ======
# ----------------------------------------------------------------------
@login_required
def teacher_home(request):
    if request.user.role != 'teacher':
        return HttpResponseForbidden("You are not allowed to access this page.")
        
    try:
        # Get the specific teacher profile for the logged-in user
        current_teacher = request.user.teacher_profile 
    except Teacher.DoesNotExist:
        logout(request)
        return redirect('login') 

    # Get lists for the dashboard
    all_teachers = Teacher.objects.all()
    all_students = Student.objects.all() 

    context = {
        'teacher': current_teacher,  # The specific logged-in teacher for the profile section
        'teachers': all_teachers,    # The list of ALL teachers for the dashboard list
        'students': all_students,    # The list of ALL students for the dashboard list
        'notifications': ["Welcome to your personalized dashboard!"]
    }
    
    return render(request, 'teacher_home.html', context)


@login_required
def add_teacher(request):
    if request.user.role != 'teacher':
        return HttpResponseForbidden("You are not allowed to access this page.")
    # NOTE: This view is typically used by an admin or another teacher to add users. 
    # For a simple system, the registration page handles user creation.
    # If you intend to keep this, ensure TeacherForm handles CustomUser creation.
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
    # Deleting the Teacher profile will cascade and delete the linked CustomUser
    teacher.user.delete()
    return redirect('teacher_home')

@login_required
def add_student(request):
    if request.user.role != 'teacher':
        return HttpResponseForbidden("You are not allowed to access this page.")
    # NOTE: Same caution as add_teacher applies. Registration usually handles this.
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
    # Deleting the Student profile will cascade and delete the linked CustomUser
    student.user.delete()
    return redirect('teacher_home')