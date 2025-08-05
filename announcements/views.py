from django.shortcuts import render, redirect
from .models import Announcement
from django.utils import timezone
from django.utils.timezone import now
from django.http import JsonResponse
from django.shortcuts import render
from django.contrib import messages
from datetime import date, datetime
import imghdr
import os
from django.http import HttpResponse
from django.db.models import Q
from django.core.exceptions import ValidationError


def view_announcements(request):
    announcements = Announcement.objects.filter(expiry_date__gte=timezone.now().date())
    return render(request, "announcements/view_announcements.html", {"announcements": announcements})

def homepage(request):
    announcements = Announcement.objects.filter(expiry_date__gte=now())  # Fetch active announcements
    return render(request, "announcements/homepage.html", {"announcements": announcements})

def get_announcements(request):
    announcements = Announcement.objects.filter(expiry_date__gte=now())
    data = [{
        "content": a.content,
        "file": a.file.url if a.file else None  # include file URL if exists
    } for a in announcements]
    return JsonResponse(data, safe=False)

def admin_announcements(request):
    # Automatically delete expired announcements
    expired_announcements = Announcement.objects.filter(expiry_date__lt=timezone.now().date())
    for announcement in expired_announcements:
        announcement.delete()

    announcements = Announcement.objects.filter(expiry_date__gte=timezone.now().date())

    query = request.GET.get("q")
    month = request.GET.get("month")
    week = request.GET.get("week")

    # Filter by search text
    if query:
        announcements = announcements.filter(
            Q(content__icontains=query)
        )

    # Filter by month
    if month:
        announcements = announcements.filter(expiry_date__month=int(month))

    # Filter by week (of the month)
    if week:
        try:
            week = int(week)
            announcements = [a for a in announcements if ((a.expiry_date.day - 1) // 7 + 1) == week]
        except:
            pass

    # Handle POST for new announcements
    if request.method == "POST":
        content = request.POST.get("content")
        expiry_date_str = request.POST.get("expiry_date")
        file = request.FILES.get("announcement_file")

        try:
            expiry_date = date.fromisoformat(expiry_date_str)
            if expiry_date < date.today():
                messages.error(request, "Expiry date cannot be in the past.")
            else:
                if file:
                    try:
                        validate_announcement_file(file)
                    except ValidationError as e:
                        messages.error(request, str(e))
                        return redirect("admin_announcements")

                Announcement.objects.create(
                    content=content,
                    expiry_date=expiry_date,
                    file=file
                )
                messages.success(request, "Announcement uploaded successfully!")
        except ValueError:
            messages.error(request, "Invalid date format. Please enter a valid date.")

        return redirect("admin_announcements")

    return render(request, "announcements/admin_announcements.html", {
        "announcements": announcements,
        "today": date.today().isoformat()
    })

def delete_announcement(request, announcement_id):
    Announcement.objects.filter(id=announcement_id).delete()
    messages.success(request, "Announcement deleted successfully!")
    return redirect("admin_announcements")


def edit_announcement(request, announcement_id):
    try:
        announcement = Announcement.objects.get(id=announcement_id)
    except Announcement.DoesNotExist:
        return HttpResponse("Error: Announcement not found", status=404)

    if request.method == 'POST':
        content = request.POST.get('content')
        expiry_date_str = request.POST.get('expiry_date')
        file = request.FILES.get('announcement_file')

        try:
            expiry_date = date.fromisoformat(expiry_date_str)
            if expiry_date < date.today():
                messages.error(request, "Expiry date cannot be in the past.")
                return redirect("edit_announcement", announcement.id)
            else:
                announcement.content = content
                announcement.expiry_date = expiry_date

                if file:
                    try:
                        validate_announcement_file(file)
                    except ValidationError as e:
                        messages.error(request, str(e))
                        return redirect("edit_announcement", announcement.id)

                    announcement.file = file

                announcement.save()
                messages.success(request, "Announcement updated successfully!")
                return redirect("admin_announcements")

        except ValueError:
            messages.error(request, "Invalid date format. Please enter a valid date.")
            return redirect("edit_announcement", announcement.id)

    return render(request, 'announcements/edit_announcement.html', {
        'announcement': announcement,
        'today': date.today().isoformat()
    })

def validate_announcement_file(value):
    allowed_image_types = ["jpeg", "png", "gif"]
    allowed_document_types = [".pdf"]

    max_image_size = 4 * 1024 * 1024  # 4 MB
    max_document_size = 4 * 1024 * 1024  # 4 MB

    ext = os.path.splitext(value.name)[1].lower()  # e.g., ".docx", ".pdf", ".jpg"
    file_type = imghdr.what(value)  # Only detects image types

    # If it's an image
    if file_type in allowed_image_types:
        if value.size > max_image_size:
            raise ValidationError("Image size must not exceed 4MB.")
        return  # Valid image

    # If it's a document
    if ext in allowed_document_types:
        if value.size > max_document_size:
            raise ValidationError("PDF size must not exceed 4MB.")
        return  # Valid document

    # If neither valid image nor valid document
    raise ValidationError("Only PDF, JPG, PNG, and GIF files are allowed.")
