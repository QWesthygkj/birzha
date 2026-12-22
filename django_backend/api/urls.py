from django.urls import path
from . import views

urlpatterns = [
    path('register', views.register),
    path('login', views.login),
    path('me', views.me),
    path('vacancies', views.vacancies),
    path('vacancies/<int:vid>', views.vacancy_detail),
    path('vacancies/<int:vid>/applications', views.vacancy_applications),
    path('applications', views.create_application),
    path('applications/my', views.my_applications),
    path('applications/<int:aid>/status', views.change_status),
]
