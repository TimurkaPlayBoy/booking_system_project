from django.contrib.auth import login
from django.shortcuts import render, redirect
from .forms import RegisterForm


def home_view(request):
    return render(request, 'core/home.html')


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'core/register.html', {'form': form})