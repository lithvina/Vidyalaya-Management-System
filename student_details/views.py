from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages  # For success/error messages
from .models import StudentRecord
from .forms import StudentRecordForm

# Home View
def student_home(request):
    return render(request, "student_details/home2.html")

# Upload Details
def upload_details(request):
    if request.method == 'POST':
        form = StudentRecordForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Details uploaded successfully.")
            return redirect('upload_details')
        else:
            messages.error(request, "Error uploading details. Please check the form.")
    else:
        form = StudentRecordForm()
    return render(request, 'student_details/upload_details.html', {'form': form})

# View Details with Search
def view_details(request):
    query = request.GET.get('q')
    records = StudentRecord.objects.all()

    if query:
        records = records.filter(
            REGISTER_NUMBER__icontains=query
        ) | records.filter(
            STUDENT_NAME__icontains=query
        ) | records.filter(
            ADMISSION_NUMBER__icontains=query
        )

    return render(request, 'student_details/view_details.html', {'records': records})

# Edit Record
def edit_record(request, record_id):
    record = get_object_or_404(StudentRecord, id=record_id)
    if request.method == 'POST':
        form = StudentRecordForm(request.POST, request.FILES, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, "Record updated successfully.")
            return redirect('view_details')
        else:
            messages.error(request, "Error updating record. Please check the form.")
    else:
        form = StudentRecordForm(instance=record)
    return render(request, 'student_details/edit_record.html', {'form': form})

# Delete Record
def delete_record(request, record_id):
    record = StudentRecord.objects.get(id=record_id)
    record.delete()
    messages.success(request, "Record deleted successfully!")
    return redirect('view_details')
from django.shortcuts import render, get_object_or_404
from .models import StudentRecord  # adjust model name accordingly

def view_document(request, pk, doc_type):
    record = get_object_or_404(StudentRecord, pk=pk)
    
    document_url = None
    if doc_type == 'photo':
        document_url = record.STUDENT_PHOTO.url
    elif doc_type == 'AADHAAR_CARD':
        document_url = record.AADHAAR_CARD.url
    elif doc_type == 'CASTE_CERTIFICATE':
        document_url = record.CASTE_CERTIFICATE.url
    elif doc_type == 'BIRTH_CERTIFICATE':
        document_url = record.BIRTH_CERTIFICATE.url
    elif doc_type == 'AADHAAR':
        document_url = record.PARENT_AADHAAR.url

    return render(request, 'student_details/view_document.html', {
        'document_url': document_url,
        'record': record,
        'doc_type': doc_type,
    })