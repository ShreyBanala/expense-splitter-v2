from rest_framework.routers import DefaultRouter
from .views import GroupViewSet,MemberViewSet,ExpenseViewSet


new_router=DefaultRouter()

new_router.register("groups",GroupViewSet)
new_router.register("members",MemberViewSet)
new_router.register("expenses",ExpenseViewSet)

urlpatterns=new_router.urls