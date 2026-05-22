from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model

User = get_user_model()

class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@exemple.com'})
    )

    class Meta:
        model = User
        # l'ordre ici : email sera utilisé pour login (USERNAME_FIELD)
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            # garde la classe 'form-control' partout
            field.widget.attrs.update({'class': 'form-control'})
        # rendre l'input email type email
        self.fields['email'].widget.input_type = 'email'

class LoginForm(AuthenticationForm):
    """
    AuthenticationForm expects a field 'username' — with CustomUser.USERNAME_FIELD='email'
    it will still be named 'username' in the form, but it must behave like an email field.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # show email input instead of generic text
        self.fields['username'].widget = forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'email@example.com',
            'autofocus': True
        })
        self.fields['username'].label = "Email"
        self.fields['password'].widget.attrs.update({'class': 'form-control'})

class UserUpdateForm(forms.ModelForm):
    """
    Form to update basic user fields (CustomUser).
    """
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'phone_number', 'address', 'city', 'country']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom d’utilisateur'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@exemple.com'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+33 ...'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Adresse'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ville'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pays'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        qs = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Cette adresse email est déjà utilisée.")
        return email
