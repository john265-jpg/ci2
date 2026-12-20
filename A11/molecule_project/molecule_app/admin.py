from django.contrib import admin
from .models import MoleculeSubmission


@admin.register(MoleculeSubmission)
class MoleculeSubmissionAdmin(admin.ModelAdmin):
    list_display = ('smiles', 'received_at')
    ordering = ('-received_at',)
    readonly_fields = ('received_at',)

# Register your models here.
