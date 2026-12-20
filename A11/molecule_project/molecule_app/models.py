from django.db import models


class MoleculeSubmission(models.Model):
    smiles = models.TextField()
    received_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.smiles} - {self.received_at}"
