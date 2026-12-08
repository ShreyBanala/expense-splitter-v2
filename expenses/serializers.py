from .models import Group,Member,Expense 
from rest_framework import serializers
from django.core.exceptions import ValidationError

class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model=Group
        fields=["id", "name" , "created_at"]

class MemberSerializer(serializers.ModelSerializer):
    class Meta:
        model=Member
        fields=["id","group" ,"name"]

class ExpenseSerializer(serializers.ModelSerializer):
    def validate(self,data):
        if self.instance: 
            group=data.get("group",self.instance.group)
            split_among=data.get("split_among",self.instance.split_among.all())
            paid_by=data.get("paid_by",self.instance.paid_by)
        else:
            group = data["group"]
            split_among=data["split_among"]
            paid_by=data["paid_by"]
        if paid_by.group!=group:
            raise serializers.ValidationError("The payer must be member of the selected group")
        for member in split_among:
            if member.group!=group: 
                raise serializers.ValidationError("All selected members must be a part of the selected group")
        
        return data

    class Meta:
        model=Expense
        fields=["id", "group" ,"description", "amount", "paid_by", "split_among", "created_at"]