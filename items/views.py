from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import ItemForm
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from datetime import datetime
from .models import Item

def verified_user_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if hasattr(request.user, 'profile') and request.user.profile.is_verified:
                return view_func(request, *args, **kwargs)
            else:
                messages.warning(request, "You need to be a verified user to perform this action.")
                return redirect('home')  # Or another safe page
        else:
            return redirect('custom_login')
    return wrapper

def home(request):
    # Show the most recent lost items (status="lost")
    latest_lost_items = Item.objects.order_by('-date')[:6]

    context = {
        'now': datetime.now(),
        'latest_lost_items': latest_lost_items
    }
    return render(request, 'home.html', context)

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def custom_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')  # Redirect to your success page or homepage
        else:
            messages.error(request, "Invalid username or password.")
            return render(request, 'registration/login.html')
    else:
        return render(request, 'registration/login.html')

def custom_logout(request):
    logout(request)  # Logs out the user, clearing the session
    return redirect('home') 


@login_required
@verified_user_required
def report_item(request):
    if request.method == 'POST':
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user  # Link the report to the logged-in user
            item.save()
            messages.success(request, "Your item has been reported successfully.")
            return redirect('item_list')  # Redirect to list after adding
    else:
        form = ItemForm()

    return render(request, 'items/report_item.html', {'form': form})

def item_list(request):
    # Get all items ordered by most recent first
    items = Item.objects.all().order_by('-date')

    # Pass items to template
    return render(request, 'items/item_list.html', {'items': items})

def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    return render(request, 'items/item_detail.html', {'item': item})

@login_required
@verified_user_required
def edit_item(request, pk):
    item = get_object_or_404(Item, pk=pk)

    # Only the reporting user can edit the item!
    if item.user != request.user:
        messages.error(request, "You don't have permission to edit this report.")
        return redirect('item_detail', pk=item.pk)

    if request.method == 'POST':
        form = ItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Your report has been updated.")
            return redirect('item_detail', pk=item.pk)
    else:
        form = ItemForm(instance=item)

    return render(request, 'items/edit_item.html', {'form': form, 'item': item})

@login_required
@verified_user_required
def delete_item(request, pk):
    item = get_object_or_404(Item, pk=pk)

    # Only the owner can delete the report
    if item.user != request.user:
        messages.error(request, "You don't have permission to delete this report.")
        return redirect('item_detail', pk=item.pk)

    if request.method == 'POST':
        item.delete()
        messages.success(request, "Your report has been deleted successfully.")
        return redirect('item_list')  # Go back to list after deletion

    return render(request, 'items/confirm_delete.html', {'item': item})