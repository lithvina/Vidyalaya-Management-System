from django.http import HttpResponse
from django.contrib import messages
from django.shortcuts import render, redirect
from .models import GalleryImage
from .forms import GalleryImageForm
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404


def gallery_home(request):
    return render(request, 'gallery/gallery_home.html')


def upload_image(request):
    if request.method == 'POST':
        form = GalleryImageForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Image uploaded successfully!")  # Success message
            return redirect('upload_gallery')  # Refresh page after upload
        else:
            messages.error(request, "Failed to upload image. Please try again.")  # Error message
    
    images = GalleryImage.objects.all()  # Fetch all images
    form = GalleryImageForm()
    return render(request, 'gallery/upload_gallery.html', {'form': form, 'images': images})

def delete_image(request, image_id):
    image = get_object_or_404(GalleryImage, id=image_id)
    
    if image:
        image.delete()
        messages.success(request, "Image deleted successfully!")  # Success message
    else:
        messages.error(request, "Image not found or could not be deleted.")  # Error message
    
    return redirect('upload_gallery')

def view_gallery(request):
    images = GalleryImage.objects.all()
    paginator = Paginator(images, 6)  # Show 6 images per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'gallery/view_gallery.html', {'page_obj': page_obj})