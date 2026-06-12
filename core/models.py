from django.db import models

# Create your models here.
class AudioUpload(models.Model):
    file = models.FileField(upload_to='songs/')