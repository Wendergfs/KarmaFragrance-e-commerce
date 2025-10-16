from django.db import models
from django.utils.translation import gettext_lazy as _




class Detection(models.Model):
	"""Store image uploads and model detections."""
	image = models.ImageField(upload_to='ai_assistant/uploads/')
	created_at = models.DateTimeField(auto_now_add=True)
	detections = models.JSONField(null=True, blank=True) # list of {label, conf, bbox}

	class Meta:
		ordering = ['-created_at']

	def __str__(self):
		return f"Detection {self.pk} @ {self.created_at.isoformat()}"