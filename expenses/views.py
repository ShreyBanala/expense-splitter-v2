
from rest_framework.decorators import action
from rest_framework.response import Response
from .balances import get_balances, settle_up
from django.shortcuts import render
from .models import Group,Member,Expense 
from .serializers import GroupSerializer, MemberSerializer,ExpenseSerializer
from rest_framework import viewsets

# Create your views here.
class GroupViewSet(viewsets.ModelViewSet): 
    queryset=Group.objects.all()
    serializer_class=GroupSerializer
    @action(detail=True, methods=["get"])
    def balances(self, request, pk=None):
        group = self.get_object()
        balances = get_balances(group)
        data = {member.name :str(balance) for member,balance in balances.items()}
        return Response(data)
    @action (detail=True,methods=["get"])
    def settle_up(self,request,pk=None):
        group=self.get_object()
        payments=settle_up(group)
        return Response(payments)
class MemberViewSet(viewsets.ModelViewSet):
    queryset=Member.objects.all()
    serializer_class=MemberSerializer

class ExpenseViewSet(viewsets.ModelViewSet):
    queryset=Expense.objects.all()
    serializer_class=ExpenseSerializer
