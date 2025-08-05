import re
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from datetime import datetime
from .models import QuestionPaper
from .forms import QuestionPaperForm
from django.db.models import Q
from django.utils.translation import gettext as _


def question_home(request):
    return render(request, 'question/home1.html')


def dashboard(request):
    query = request.GET.get("q", "").strip()
    form = QuestionPaperForm()

    if request.method == "POST":
        form = QuestionPaperForm(request.POST, request.FILES)
        title = request.POST.get("title", "").strip()
        subject = request.POST.get("subject")
        year = request.POST.get("year")
        pdf = request.FILES.get("pdf")

        #  File size validation BEFORE form.is_valid()
        if pdf and pdf.size > 4 * 1024 * 1024:
            messages.error(request, "PDF size must not exceed 4MB.")
        #  Other validations
        elif not title or not re.match(r'^[A-Za-z ]+$', title):
            messages.error(request, "Title must contain only alphabetic characters (A-Z or a-z).")
        elif subject == "Select" or not subject:
            messages.error(request, "Please select a valid subject.")
        elif year == "Select" or not year:
            messages.error(request, "Please select a valid year.")
        elif form.is_valid():
            form.save()
            messages.success(request, "Question Paper uploaded successfully!")
            return redirect("dashboard")
        else:
            messages.error(request, "Failed to upload the question paper. Please upload only valid PDF files.")

    if query:
        if query.isdigit() and len(query) == 4:  # Year search
            papers = QuestionPaper.objects.filter(year__iexact=query)
        elif len(query) >= 2:
            papers = QuestionPaper.objects.filter(
                Q(title__icontains=query) |
                Q(subject__icontains=query)
            )
        else:
            papers = QuestionPaper.objects.none()
    else:
        papers = QuestionPaper.objects.all()

    for paper in papers:
        if not paper.pdf:
            paper.pdf_url = None
        else:
            try:
                paper.pdf_url = paper.pdf.url
            except ValueError:
                paper.pdf_url = None

    current_year = datetime.now().year
    years = [str(y) for y in range(2020, current_year + 1)]

    return render(request, "question/dashboard.html", {
        "papers": papers,
        "form": form,
        "years": years,
    })


    
def view_papers(request):
    subject = request.GET.get('subject', '')
    year = request.GET.get('year', '')

    papers = QuestionPaper.objects.all()

    if subject:
        papers = papers.filter(subject=subject)
    if year and year != "all":
        papers = papers.filter(year=year)

    subjects = QuestionPaper.objects.values_list('subject', flat=True).distinct()

    # Dynamically create year list from 2020 to current year
    current_year = datetime.now().year
    years = list(range(2020, current_year + 1))

    return render(request, 'question/view_papers.html', {
        'papers': papers,
        'subjects': subjects,
        'years': years
    })



def upload_paper(request):
    if request.method == 'POST':
        form = QuestionPaperForm(request.POST, request.FILES)
        
        if form.is_valid():
            form.save()
            messages.success(request, "Question paper uploaded successfully!")
            return redirect('dashboard')  # Redirect to the dashboard or another page after successful upload
        else:
            # If form is invalid (including failed PDF validation), show an error message
            messages.error(request, "Failed to upload the question paper. Please check the form and try again.")
    else:
        form = QuestionPaperForm()  # Initialize an empty form when the request is GET
    
    return render(request, 'dashboard.html', {'form': form})

def delete_paper(request, paper_id):
    if request.method == "POST":
        paper = get_object_or_404(QuestionPaper, id=paper_id)
        paper.delete()
        messages.success(request, "Question Paper Successfully deleted")  # Success message for deletion
        return redirect('dashboard')

MAX_FILE_SIZE = 4 * 1024 * 1024  # 1MB

def edit_paper(request, paper_id):
    paper = get_object_or_404(QuestionPaper, id=paper_id)

    if request.method == "POST":
        form = QuestionPaperForm(request.POST, request.FILES, instance=paper)
        uploaded_file = request.FILES.get("pdf", None)

        if uploaded_file:
            #  Validate file first
            if uploaded_file.size > MAX_FILE_SIZE:
                form.add_error("pdf", _("File size should not exceed 4MB."))
            elif not uploaded_file.name.lower().endswith(".pdf"):
                form.add_error("pdf", _("Only PDF files are allowed."))
            else:
                
                if paper.pdf:
                    paper.pdf.delete(save=False)

                paper = form.save(commit=False)
                paper.pdf = uploaded_file
                paper.save()

                messages.success(request, "Question paper updated successfully!")
                return redirect("dashboard")
        else:
            # No new PDF uploaded, validate and save the rest
            if form.is_valid():
                form.save()
                messages.success(request, "Question paper updated successfully (PDF unchanged).")
                return redirect("dashboard")
    else:
        form = QuestionPaperForm(instance=paper)

    current_year = datetime.now().year
    years = [str(y) for y in range(2020, current_year + 1)]

    return render(request, "question/edit_paper.html", {
        "form": form,
        "paper": paper,
        "years": years,
    })

def delete_pdf(request, id):
    paper = get_object_or_404(QuestionPaper, id=id)
    
    if paper.pdf:
        paper.pdf.delete(save=False)
        paper.pdf = None
        paper.save()
        messages.success(request, "PDF deleted successfully.")
    else:
        messages.info(request, "No PDF to delete.")
    
    return redirect('edit_paper', paper_id=id)