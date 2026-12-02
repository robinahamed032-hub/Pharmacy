from django.db import models
from django.contrib.auth.models import User
from accounts.models import Branch
from suppliers.models import Supplier


class Medicine(models.Model):
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, null=True, blank=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=150)
    generic_name = models.CharField(max_length=150)
    batch_no = models.CharField(max_length=50, blank=True, null=True)
    barcode = models.CharField(max_length=100, blank=True, null=True)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField(default=0)
    damaged_quantity = models.PositiveIntegerField(default=0)
    expiry_date = models.DateField()

    def __str__(self):
        return f"{self.name} ({self.branch.name if self.branch else 'Main'})"


class StockTransfer(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )
    source_medicine = models.ForeignKey(Medicine, on_delete=models.SET_NULL, null=True, blank=True)
    medicine_name = models.CharField(max_length=150)
    from_branch = models.ForeignKey(Branch, related_name='outgoing_transfers', on_delete=models.CASCADE)
    to_branch = models.ForeignKey(Branch, related_name='incoming_transfers', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PENDING')
    requested_by = models.ForeignKey(User, related_name='transfer_requests', on_delete=models.SET_NULL, null=True, blank=True)
    approved_by = models.ForeignKey(User, related_name='transfer_approvals', on_delete=models.SET_NULL, null=True, blank=True)
    note = models.CharField(max_length=255, blank=True)
    transferred_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.medicine_name}: {self.from_branch} -> {self.to_branch} ({self.quantity}) [{self.status}]"