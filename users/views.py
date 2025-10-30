from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from .forms import RegisterForm, LoginForm
from django.contrib.auth.forms import AuthenticationForm
from allauth.account.utils import perform_login
from django.contrib.auth.decorators import login_required

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(request)  # important pour allauth
            perform_login(request, user, email_verification='optional')
            return redirect('product_list')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('product_list')
    else:
        form = LoginForm()
    return render(request, 'users/login.html', {'form': form})



def logout_view(request):
    logout(request)
    return render(request, 'users/logout.html')


@login_required
def profile_view(request):
    """
    Affiche le profil de l'utilisateur connecté.
    """
    user = request.user
    context = {
        'user': user,
    }
    return render(request, 'users/profile.html', context)
