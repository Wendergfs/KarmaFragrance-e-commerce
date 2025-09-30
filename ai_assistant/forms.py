from django import forms
from .models import Detection




class DetectionUploadForm(forms.ModelForm):
	class Meta:
		model = Detection
		fields = ('image',)