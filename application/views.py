import os
import uuid
import csv
import base64
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.urls import reverse
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.template.loader import get_template
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
from django.db.models import Q
from xhtml2pdf import pisa
from .models import StudentApplication

def home(request):
    return render(request, "home.html")  # Ensure home.html exists in your templates folder

def application_form(request):
    return render(request, 'application/application_form.html')

def view_applications(request):
    query = request.GET.get('q', '').strip()
    applications = StudentApplication.objects.all()

    if query:
        applications = applications.filter(
            Q(student_name__icontains=query) |
            Q(gender__iexact=query) |
            Q(religion__icontains=query) |
            Q(father_name__icontains=query) |
            Q(mother_name__icontains=query) |
            Q(standard__icontains=query) |
            Q(status__icontains=query)
        )

    return render(request, 'application/view_applications.html', {'applications': applications, 'query': query})

def manage_applications(request, application_id, status):
    """ Update the status of an application (Selected/Rejected) """
    application = get_object_or_404(StudentApplication, id=application_id)

    if status == 'selected':
        application.status = 'Selected'
    elif status == 'rejected':
        application.status = 'Rejected'

    application.save()
    return redirect('view_applications')

def application_preview(request, application_id):
    application = get_object_or_404(StudentApplication, id=application_id)
    return render(request, 'application/preview.html', {'form_data': application})

def edit_application(request, application_id):
    """ Edit application details """
    application = get_object_or_404(StudentApplication, id=application_id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        application.status = new_status
        application.save()
        return redirect('view_applications')

    # Handle GET request (show the form)
    return render(request, "application/edit_application.html", {"application": application})


def admin_preview(request, application_id):
    application = get_object_or_404(StudentApplication, pk=application_id)
    return render(request, 'application/admin_preview.html', {'form_data': application})

def export_filtered_applications_csv(request, status):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{status.lower()}_applications.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Student Name', 'DOB', 'Place of Birth', 'Gender', 'Blood Group', 'Mother Tongue',
        'Nationality', 'Religion', 'Previous School', 'Grade', 'Marks', 'Father Name',
        'Father Email', 'Father Mobile', 'Father Office', 'Mother Name', 'Mother Email',
        'Mother Mobile', 'Mother Office', 'Residential Address', 'Class Applied', 'Category', 'Status'
    ])

    filtered_apps = StudentApplication.objects.filter(status__iexact=status)
    
    if not filtered_apps.exists():
        messages.warning(request, f"No {status} applications found to export.")
        return redirect('view_applications')  # redirect to your view page
        
    for app in filtered_apps:
        writer.writerow([
            app.student_name, app.dob, app.place_of_birth, app.gender, app.blood_group,
            app.mother_tongue, app.nationality, app.religion, app.previous_school,
            app.grade, app.marks, app.father_name, app.father_email, app.father_mobile,
            app.father_office, app.mother_name, app.mother_email, app.mother_mobile,
            app.mother_office, app.residential_address, app.standard,
            app.applied_category, app.status
        ])

    return response

def export_all_applications_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="all_applications.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Student Name', 'DOB', 'Place of Birth', 'Gender', 'Blood Group', 'Mother Tongue',
        'Nationality', 'Religion', 'Previous School', 'Grade', 'Marks', 'Father Name',
        'Father Email', 'Father Mobile', 'Father Office', 'Mother Name', 'Mother Email',
        'Mother Mobile', 'Mother Office', 'Residential Address', 'Class Applied', 'Category', 'Status'
    ])

    applications = StudentApplication.objects.all()

    for app in applications:
        writer.writerow([
            app.student_name, app.dob, app.place_of_birth, app.gender, app.blood_group,
            app.mother_tongue, app.nationality, app.religion, app.previous_school,
            app.grade, app.marks, app.father_name, app.father_email, app.father_mobile,
            app.father_office, app.mother_name, app.mother_email, app.mother_mobile,
            app.mother_office, app.residential_address, app.standard,
            app.applied_category, app.status
        ])

    return response

@require_POST
def delete_applications(request):
    ids_str = request.POST.get("application_ids", "")
    ids = [int(id) for id in ids_str.split(",") if id.strip().isdigit()]
    if ids:
        applications = StudentApplication.objects.filter(id__in=ids)
        deleted_count = applications.count()
        applications.delete()
        messages.success(request, f"{deleted_count} application(s) deleted successfully.")
    else:
        messages.warning(request, "No valid applications selected for deletion.")
    return redirect("view_applications")

    return render(request, "application/edit_application.html", {"application": application})


def preview_form(request):
    form_data = request.session.get('form_data', {})
    return render(request, "application/preview.html", {
        "form_data": form_data,  
        "MEDIA_URL": settings.MEDIA_URL
    })
def generate_pdf(request):
    form_data = request.session.get("form_data", {})

    # Check if student_photo exists
    if "student_photo" in form_data and form_data["student_photo"]:
        # Construct the full image path correctly
        image_path = os.path.join(settings.MEDIA_ROOT, form_data["student_photo"].replace("/", os.sep).replace("\\", os.sep))

        print(f"🔍 Checking corrected image path: {image_path}")  # Debugging Log

        # Check if file exists
        if os.path.exists(image_path):
            try:
                with open(image_path, "rb") as img_file:
                    encoded_string = base64.b64encode(img_file.read()).decode("utf-8")
                    form_data["student_photo_base64"] = f"data:image/jpeg;base64,{encoded_string}"
                print("✅ Image successfully converted to Base64")
            except Exception as e:
                print(f"❌ Error reading image: {e}")
                form_data["student_photo_base64"] = None
        else:
            print("❌ Image not found at the given path!")
            form_data["student_photo_base64"] = None  # Handle missing images gracefully

    # Render template with data
    template = get_template("application/pdf_template.html")
    html = template.render({"form_data": form_data})

    # Create PDF response
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="application_form.pdf"'
    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse("Error while generating PDF", status=500)

    return response

def submit_form(request):
    if request.method == "POST":
        student_photo = request.FILES.get("student_photo")  # Get uploaded image

        # Handle temporary image saving
        if student_photo:
            temp_filename = f"temp_{uuid.uuid4().hex}_{student_photo.name}"  # Unique filename
            temp_path = os.path.join("temp", temp_filename)  # Path inside media/temp/
            default_storage.save(os.path.join(settings.MEDIA_ROOT, temp_path), ContentFile(student_photo.read()))
            file_path = f"/media/{temp_path}"  # Relative path for displaying in preview

        else:
            file_path = None  # No image uploaded

        # Get form data
        form_data = {
            "standard": request.POST.get("standard"),
            "applied_category": request.POST.get("applied_category"),
            "student_name": request.POST.get("student_name"),
            "dob": request.POST.get("dob"),
            "place_of_birth": request.POST.get("place_of_birth"),
            "gender": request.POST.get("gender"),
            "blood_group": request.POST.get("blood_group"),
            "mother_tongue": request.POST.get("mother_tongue"),
            "nationality": request.POST.get("nationality"),
            "religion": request.POST.get("religion"),
            "previous_school": request.POST.get("previous_school"),
            "grade": request.POST.get("grade"),
            "marks": request.POST.get("marks"),
            "max_marks":request.POST.get("max_marks"),
            "father_name": request.POST.get("father_name"),
            "father_email": request.POST.get("father_email"),
            "father_mobile": request.POST.get("father_mobile"),
            "father_office": request.POST.get("father_office"),
            "mother_name": request.POST.get("mother_name"),
            "mother_email": request.POST.get("mother_email"),
            "mother_mobile": request.POST.get("mother_mobile"),
            "mother_office": request.POST.get("mother_office"),
            "residential_address": request.POST.get("residential_address"),
            "declaration": request.POST.get("declaration") == "on",
            "student_photo": file_path,  # Save temporary image path
        }

        # Save data in session for preview
        request.session["form_data"] = form_data

        return redirect("preview_form")  # Redirect to preview page

    return HttpResponse("Invalid request method", status=400)

def final_submit(request):
    """ Saves the form data from session to the database """
    form_data = request.session.get("form_data", None)

    if not form_data:
        messages.error(request, "Error: No form data found. Please fill out the form first.")
        return redirect("application_form")  # Redirect to form if data is missing
# Get max_marks from POST or fallback
    max_marks = request.POST.get("max_marks")
    max_marks_value = int(max_marks) if max_marks else 600
    # Save the form data to the database
    student = StudentApplication(
        standard=form_data.get("standard"),
        applied_category=form_data.get("applied_category"),
        student_name=form_data.get("student_name"),
        dob=form_data.get("dob"),
        place_of_birth=form_data.get("place_of_birth"),
        gender=form_data.get("gender"),
        blood_group=form_data.get("blood_group"),
        mother_tongue=form_data.get("mother_tongue"),
        nationality=form_data.get("nationality"),
        religion=form_data.get("religion"),
        previous_school=form_data.get("previous_school"),
        grade=form_data.get("grade"),
        marks=form_data.get("marks"),
        max_marks=form_data.get("max_marks"),
        father_name=form_data.get("father_name"),
        father_email=form_data.get("father_email"),
        father_mobile=form_data.get("father_mobile"),
        father_office=form_data.get("father_office"),
        mother_name=form_data.get("mother_name"),
        mother_email=form_data.get("mother_email"),
        mother_mobile=form_data.get("mother_mobile"),
        mother_office=form_data.get("mother_office"),
        residential_address=form_data.get("residential_address"),
        declaration=form_data.get("declaration") == "on",
        student_photo=form_data.get("student_photo"),  # Save photo path
    )
    student.save()

    # Clear session after saving
    request.session.pop("form_data", None)

    

    return redirect(reverse("home"))  # ✅ Ensure it redirects to "home"
def delete_application(request, id):
    application = get_object_or_404(StudentApplication, id=id)
    application.delete()
    messages.success(request, "Application deleted successfully!")
    return redirect('view_applications')