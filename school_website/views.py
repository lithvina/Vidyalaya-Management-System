from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.template.loader import get_template
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.files.storage import FileSystemStorage

from xhtml2pdf import pisa
import json
import os
import uuid
import base64

from application.models import StudentApplication  # Ensure models are imported
from eventapp.models import Event  # Import Event model from eventapp


### ✅ FIXED: SINGLE home() VIEW ###
def home(request):
    events = list(Event.objects.values("title", "date", "description"))  # Convert QuerySet to list
    events_json = json.dumps(events, default=str)  # Convert dates to strings
    return render(request, "home.html", {"events_json": events_json})


### ✅ @login_required APPLIED ONLY TO DASHBOARD ###
@login_required
def dashboard(request):
    return render(request, "dashboard.html")


### ✅ PREVIEW FORM FUNCTION ###
def preview_form(request):
    form_data = request.session.get('form_data', {})
    return render(request, "preview.html", {
        "form_data": form_data,  
        "MEDIA_URL": settings.MEDIA_URL
    })


### ✅ GENERATE PDF FUNCTION (Fixed) ###
def generate_pdf(request):
    form_data = request.session.get("form_data", {})

    # Convert student photo to Base64 if exists
    if "student_photo" in form_data and form_data["student_photo"]:
        image_path = os.path.join(settings.MEDIA_ROOT, form_data["student_photo"].lstrip("/"))

        if os.path.exists(image_path):
            try:
                with open(image_path, "rb") as img_file:
                    encoded_string = base64.b64encode(img_file.read()).decode("utf-8")
                    form_data["student_photo_base64"] = f"data:image/jpeg;base64,{encoded_string}"
            except Exception as e:
                form_data["student_photo_base64"] = None
        else:
            form_data["student_photo_base64"] = None

    template = get_template("pdf_template.html")
    html = template.render({"form_data": form_data})

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="application_form.pdf"'
    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse("Error while generating PDF", status=500)

    return response


### ✅ SUBMIT FORM FUNCTION (Fixed Image Handling) ###
def submit_form(request):
    if request.method == "POST":
        student_photo = request.FILES.get("student_photo")

        if student_photo:
            temp_filename = f"temp_{uuid.uuid4().hex}_{student_photo.name}"
            temp_path = os.path.join("temp", temp_filename)
            saved_path = default_storage.save(temp_path, ContentFile(student_photo.read()))
            file_path = f"/media/{saved_path}"  # Store correct path
        else:
            file_path = None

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
            "student_photo": file_path,  # Correct file path
        }

        request.session["form_data"] = form_data
        return redirect("preview_form")

    return HttpResponse("Invalid request method", status=400)


### ✅ FINAL SUBMISSION FUNCTION (Moves Image to Permanent Storage) ###
def final_submit(request):
    form_data = request.session.get("form_data", None)

    if not form_data:
        messages.error(request, "Error: No form data found. Please fill out the form first.")
        return redirect("application_form")

    student_photo = form_data.get("student_photo")
    final_photo_path = None

    # Move temp image to final location
    if student_photo:
        temp_photo_path = student_photo.lstrip("/media/")
        final_photo_filename = f"student_photos/{uuid.uuid4().hex}_{os.path.basename(temp_photo_path)}"
        final_photo_path = os.path.join(settings.MEDIA_ROOT, final_photo_filename)

        if default_storage.exists(temp_photo_path):
            default_storage.move(temp_photo_path, final_photo_path)
            final_photo_path = f"/media/{final_photo_filename}"  # Store correct final path

    # Save form data to DB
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
        student_photo=final_photo_path,  # Save final path
    )
    student.save()

    # Clear session data
    request.session.pop("form_data", None)

    messages.success(request, "Application submitted successfully!")
    return redirect("home")