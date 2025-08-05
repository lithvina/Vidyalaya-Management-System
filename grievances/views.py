from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.db.models import Q
import json
from .models import Grievance

def home(request):
    return render(request, "grievances/index.html")

@csrf_exempt  # 🔴 Remove this in production for better security
def submit_grievance(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            full_name = data.get("full_name")
            email = data.get("email")
            phone_number = data.get("phone_number")
            category = data.get("category")  # ✅ Include category
            description = data.get("description")  # ✅ Correct field name

            # Ensure all fields are provided
            if not all([full_name, email, phone_number, category, description]):
                return JsonResponse({"error": "All fields are required"}, status=400)

            grievance = Grievance.objects.create(
                full_name=full_name,
                email=email,
                phone_number=phone_number,
                category=category,
                description=description  # ✅ Correct field name
            )

            return JsonResponse({
                "message": "Grievance submitted successfully",
                "timestamp": grievance.submitted_at.strftime("%Y-%m-%d %H:%M:%S")
            })

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON data"}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


def get_all_grievances(request):  # ✅ Make sure this function exists
    grievances = list(Grievance.objects.values("full_name", "email", "phone_number", "description", "submitted_at"))
    return JsonResponse(grievances, safe=False)

def view_grievances(request):
    query = request.GET.get('q', '')

    grievances = Grievance.objects.all()
    if query:
        grievances = grievances.filter(
            Q(full_name__icontains=query) |  
            Q(email__icontains=query) |
            Q(phone_number__icontains=query) |
               Q(category__icontains=query) |  # ✅ Added Category search
            Q(status__icontains=query) |
            Q(description__icontains=query)
        )

    return render(request, 'grievances/view_grievances.html', {'grievances': grievances, 'query': query})


def grievance_detail(request, grievance_id):
    grievance = get_object_or_404(Grievance, id=grievance_id)
    return render(request, 'grievances/grievance_detail.html', {'grievance': grievance})


def delete_grievance(request, grievance_id):
    grievance = get_object_or_404(Grievance, id=grievance_id)
    if request.method == "POST":
        grievance.delete()
        return redirect('view_grievances')
    return redirect('view_grievances')
def update_grievance_status(request, grievance_id):
    grievance = get_object_or_404(Grievance, id=grievance_id)
    
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in ["Pending", "Resolved", "In Progress", "Rejected"]:  # Validate allowed statuses
            grievance.status = new_status
            grievance.save()
    
    return redirect("view_grievances")  # Redirect back to the grievances page