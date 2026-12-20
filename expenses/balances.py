from decimal import Decimal
from .models import Expense, Member

def get_balances(group):
    # 1. get the group's members and expenses
    # 2. start paid (and later share) at Decimal("0") for every member
    # 3. loop over expenses and add to paid
    
    expenses = Expense.objects.filter(group=group)
    members=Member.objects.filter(group=group)
    paid = {member: Decimal("0") for member in members}   # setup: everyone at $0
    share = {member: Decimal("0") for member in members}

    for expense in expenses:
        paid[expense.paid_by]+=expense.amount
        split_among=expense.split_among.all()
        per_person=expense.amount/split_among.count()
        for member in split_among:
            share[member]+=per_person
    balances = {member: paid[member] - share[member] for member in members}
    return balances
        
