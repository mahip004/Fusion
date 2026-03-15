from django.urls import path
from . import views

urlpatterns = [
    path('autocomplete/designation/', views.autocomplete_designation, name='autocomplete_designation'),
    path('autocomplete/user/', views.autocomplete_user, name='autocomplete_user'),
]
