from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .models import Event
from datetime import date
import json

def home3(request):
    # Public home view: pass all events as JSON for calendar highlighting.
    events = list(Event.objects.all().values('date', 'title', 'description'))
    events_json = json.dumps(events, default=str)
    return render(request, 'eventapp/admin_calendar.html', {
        'events_json': events_json,  # used by JavaScript for calendar highlighting
        'events': events             # used for listing events on the left
    })

def admin_events(request):
    """
    Custom admin page to view and add events.
    Only events can be added for today or any future date.
    """
    events = Event.objects.all().order_by('date')
    current_date = date.today()
    return render(request, 'eventapp/admin_calendar.html', {
        'events': events,
        'current_date': current_date,
    })

def add_event(request):
    """
    Add a new event.
    Prevent adding events for any date earlier than today.
    """
    if request.method == 'POST':
        title = request.POST.get('title')
        date_str = request.POST.get('date')
        description = request.POST.get('description')

        if title and date_str:
            event_date = date.fromisoformat(date_str)
            today = date.today()
            if event_date < today:
                return HttpResponse("Error: Cannot add event for previous dates.", status=400)
            Event.objects.create(
                title=title,
                date=event_date,
                description=description
            )
        return redirect('admin_calendar')
    
    return redirect('admin_calendar')

def delete_event(request, event_id):
    """
    Delete an event by its ID.
    """
    event = get_object_or_404(Event, id=event_id)
    event.delete()
    return redirect('admin_calendar')