from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.backends import ModelBackend
from .forms import RegisterForm, LoginForm, UserUpdateForm

# register: j'utilise la méthode standard form.save(commit=True) puis perform_login si tu veux allauth
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()  # standard
            # si tu utilises allauth et veux forcer login avec verification optionnelle :
            # from allauth.account.utils import perform_login
            # perform_login(request, user, email_verification='optional')


            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, "Bienvenue ! Votre compte a été créé.")
            return redirect('product_list')
        else:
            messages.error(request, "Veuillez corriger les erreurs.")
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
    return render(request, 'users/profile.html', {'user': user})


@login_required
def profile_edit(request):
    """
    Page pour éditer les informations de l'utilisateur (CustomUser).
    """
    user = request.user
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour.")
            return redirect('users:profile')
        else:
            messages.error(request, "Veuillez corriger les erreurs.")
    else:
        form = UserUpdateForm(instance=user)

    return render(request, 'users/profile_edit.html', {'form': form})
