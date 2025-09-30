from django.contrib import admin
from .models import Detection




@admin.register(Detection)
class DetectionAdmin(admin.ModelAdmin):
	list_display = ('id', 'created_at')
	readonly_fields = ('created_at', 'detections')
	search_fields = ('detections',)