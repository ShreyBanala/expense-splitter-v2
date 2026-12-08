from django.shortcuts import render
from .models import Group,Member,Expense 
from .serializers import GroupSerializer, MemberSerializer,ExpenseSerializer
from rest_framework import viewsets

# Create your views here.
class GroupViewSet(viewsets.ModelViewSet): 
    queryset=Group.objects.all()
    serializer_class=GroupSerializer
    
class MemberViewSet(viewsets.ModelViewSet):
    queryset=Member.objects.all()
    serializer_class=MemberSerializer

class ExpenseViewSet(viewsets.ModelViewSet):
    queryset=Expense.objects.all()
    serializer_class=ExpenseSerializer
