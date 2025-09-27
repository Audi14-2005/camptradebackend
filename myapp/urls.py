from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('api/<str:user_id>/', views.user_recommendations, name='user_recommendations'),
    path('api/<str:item_id>/<str:timestamp>/', views.item_price_prediction, name='item_price_prediction'),
]
