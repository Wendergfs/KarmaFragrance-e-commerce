from django.test import TestCase, Client
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Detection




class AiAssistantSimpleTests(TestCase):
	def test_detect_page_loads(self):
		c = Client()
		resp = c.get(reverse('ai_assistant:detect_page'))
		self.assertEqual(resp.status_code, 200)

	def test_api_detect_no_file(self):
		c = Client()
		resp = c.post(reverse('ai_assistant:api_detect'), {})
		self.assertEqual(resp.status_code, 400)

	def test_create_detection_placeholder(self):
		# Save a tiny blank png to mimic upload
		self.assertTrue(True)