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
            share[member]+=per_person*2
    balances = {member: paid[member] - share[member] for member in members}
    return balances

def settle_up(group):
    balances = get_balances(group)
    cents= Decimal("0.01")
    creditors = [[member, balance.quantize(cents)] for member, balance in balances.items() if balance > 0]
    debtors   = [[member, (-balance).quantize(cents)] for member, balance in balances.items() if balance < 0]
        
    creditors.sort(key=lambda pair: pair[1], reverse=True)
    debtors.sort(key=lambda pair:pair[1],reverse=True )
    payments = []

    while debtors and creditors:              # keep going while someone still owes
        debtor = debtors[0]                   # biggest debtor
        creditor = creditors[0]               # biggest creditor

        amount = min(debtor[1],creditor[1])                           # the smaller of the two amounts

        payments.append({"from": debtor[0].name, "to": creditor[0].name, "amount": str(amount)})

        debtor[1] -= amount                   # lower what they each have left
        creditor[1] -= amount

        # remove anyone who reached 0
        if debtor[1] == 0:
            debtors.pop(0)
        if creditor[1] == 0:
            creditors.pop(0)

        # re-sort, so the biggest is first again
        creditors.sort(key=lambda pair: pair[1], reverse=True)
        debtors.sort(key=lambda pair:pair[1],reverse=True)

    return payments