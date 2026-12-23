from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from .balances import get_balances, settle_up
from .models import Expense, Group, Member

# NOTE: check these field names against your models.py before running.
# This file assumes:
#   Group(name)
#   Member(name, group)
#   Expense(description, amount, group, paid_by, split_among)
# If your Expense uses a different field than "description" (for example "title"),
# change it in make_expense() below.


def make_expense(group, description, amount, paid_by, split_among):
    expense = Expense.objects.create(
        group=group,
        description=description,
        amount=Decimal(amount),
        paid_by=paid_by,
    )
    expense.split_among.set(split_among)
    return expense


def by_name(balances):
    """Turn {Member: Decimal} into {"name": Decimal} so tests are easy to read."""
    return {member.name: balance for member, balance in balances.items()}


class BalanceTests(TestCase):
    def setUp(self):
        self.group = Group.objects.create(name="Beach Trip")
        self.james = Member.objects.create(name="James", group=self.group)
        self.priya = Member.objects.create(name="Priya", group=self.group)
        self.sam = Member.objects.create(name="Sam", group=self.group)
        everyone = [self.james, self.priya, self.sam]
        make_expense(self.group, "Dinner", "90.00", self.james, everyone)
        make_expense(self.group, "Snacks", "30.00", self.james, everyone)

    def test_balances_match_hand_math(self):
        balances = by_name(get_balances(self.group))
        self.assertEqual(balances["James"], Decimal("80.00"))
        self.assertEqual(balances["Priya"], Decimal("-40.00"))
        self.assertEqual(balances["Sam"], Decimal("-40.00"))

    def test_balances_add_up_to_zero(self):
        balances = get_balances(self.group)
        self.assertEqual(sum(balances.values()), Decimal("0"))

    def test_group_with_no_expenses_is_all_zero(self):
        ski = Group.objects.create(name="Ski Trip")
        Member.objects.create(name="Alex", group=ski)
        balances = by_name(get_balances(ski))
        self.assertEqual(balances, {"Alex": Decimal("0")})


class SettleUpTests(TestCase):
    def test_beach_trip_needs_two_payments(self):
        group = Group.objects.create(name="Beach Trip")
        james = Member.objects.create(name="James", group=group)
        priya = Member.objects.create(name="Priya", group=group)
        sam = Member.objects.create(name="Sam", group=group)
        make_expense(group, "Dinner", "120.00", james, [james, priya, sam])

        payments = settle_up(group)
        self.assertEqual(len(payments), 2)
        for payment in payments:
            self.assertEqual(payment["to"], "James")
            self.assertEqual(payment["amount"], "40.00")

    def test_four_people_settle_in_three_payments(self):
        # Builds balances of Ana +50, Ben +30, Cal -20, Dee -60 (the hand example).
        group = Group.objects.create(name="Road Trip")
        ana = Member.objects.create(name="Ana", group=group)
        ben = Member.objects.create(name="Ben", group=group)
        cal = Member.objects.create(name="Cal", group=group)
        dee = Member.objects.create(name="Dee", group=group)
        make_expense(group, "Gas", "50.00", ana, [dee])
        make_expense(group, "Tolls", "20.00", ben, [cal])
        make_expense(group, "Parking", "10.00", ben, [dee])

        payments = settle_up(group)
        self.assertEqual(
            payments,
            [
                {"from": "Dee", "to": "Ana", "amount": "50.00"},
                {"from": "Cal", "to": "Ben", "amount": "20.00"},
                {"from": "Dee", "to": "Ben", "amount": "10.00"},
            ],
        )

    def test_uneven_split_rounds_to_cents(self):
        # $100 split 3 ways gives 33.333..., which should become 33.33, not tiny leftovers.
        group = Group.objects.create(name="Dinner Club")
        a = Member.objects.create(name="A", group=group)
        b = Member.objects.create(name="B", group=group)
        c = Member.objects.create(name="C", group=group)
        make_expense(group, "Dinner", "100.00", a, [a, b, c])

        payments = settle_up(group)
        self.assertEqual(len(payments), 2)
        for payment in payments:
            self.assertEqual(payment["amount"], "33.33")

    def test_nobody_owes_means_no_payments(self):
        group = Group.objects.create(name="Ski Trip")
        Member.objects.create(name="Alex", group=group)
        self.assertEqual(settle_up(group), [])


class EndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.group = Group.objects.create(name="Beach Trip")
        james = Member.objects.create(name="James", group=self.group)
        priya = Member.objects.create(name="Priya", group=self.group)
        make_expense(self.group, "Dinner", "50.00", james, [james, priya])

    def test_balances_endpoint_returns_200_and_names(self):
        response = self.client.get(f"/api/groups/{self.group.id}/balances/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"James": "25.00", "Priya": "-25.00"})

    def test_settle_up_endpoint_returns_payment(self):
        response = self.client.get(f"/api/groups/{self.group.id}/settle_up/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), [{"from": "Priya", "to": "James", "amount": "25.00"}]
        )

    def test_missing_group_returns_404(self):
        self.assertEqual(self.client.get("/api/groups/999/balances/").status_code, 404)
        self.assertEqual(self.client.get("/api/groups/999/settle_up/").status_code, 404)
