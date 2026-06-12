from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('upload/', views.upload_song, name='upload_song'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', views.custom_logout_view, name='logout'),
    path('delete/<str:song_id>/', views.delete_song, name='delete_song'),
    path('yours/', views.yours_page, name='yours_page'),
    path('update/<str:song_id>/', views.update_song, name='update_song'),
    path('register/', views.register_user, name='register'),
    path('song/<str:song_id>/', views.song_detail, name='song_detail'),
]