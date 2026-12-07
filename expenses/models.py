from django.db import models

from django.core.validators import MinValueValidator
from decimal import Decimal
from django.core.exceptions import ValidationError


# Create your models here.



class Group(models.Model):
    name = models.CharField(max_length=100,unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Member(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name="members")
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Expense(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name="expenses")
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10, decimal_places=2,validators=[MinValueValidator(Decimal('0.01'))])
    paid_by = models.ForeignKey(Member, on_delete=models.PROTECT, related_name="expenses_paid")
    split_among = models.ManyToManyField(Member, related_name="expenses_shared")
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.description} ({self.amount})"
    def clean(self):
        if (self.paid_by_id) and (self.paid_by.group!=self.group) :
            raise ValidationError ("Wrong group. Please reenter correct group")

