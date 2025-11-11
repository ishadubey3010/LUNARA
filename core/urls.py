from django.urls import path
from . import views

urlpatterns = [
    path('add-period/', views.add_period, name='add_period'),
    path("prediction/", views.prediction_view, name="prediction"),
    path('prediction/', views.predictions, name='predictions'),
    path("health-notes/", views.health_notes, name="health_notes"),

]
