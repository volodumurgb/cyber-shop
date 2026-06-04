from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm

def register(request):
    title = 'Реєстрація'
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('catalog')
    else:
        form = UserCreationForm()
    return render(request, 'users/register.html', {'form': form, 'title': title})

from django.contrib.auth.decorators import login_required
@login_required
def profile(request):
    return render(request, 'users/profile.html')