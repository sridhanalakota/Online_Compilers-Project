from django.conf import settings
from django.db import models

LANGUAGE_CHOICES = [
    ('python', 'Python'),
    ('c', 'C'),
    ('cpp', 'C++'),
    ('java', 'Java'),
]


class CompilationHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    language = models.CharField(max_length=16, choices=LANGUAGE_CHOICES)
    code = models.TextField()
    output = models.TextField(blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} — {self.language} @ {self.created_at:%Y-%m-%d %H:%M}'
