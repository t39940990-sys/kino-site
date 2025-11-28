from django.urls import path
from . import views

app_name = 'movies'

urlpatterns = [
    path('', views.MovieListView.as_view(), name='list'),
    path('movie/<int:pk>/', views.MovieDetailView.as_view(), name='detail'),
    path('movie/upload/', views.upload_movie, name='upload'),
    path('movie/<int:movie_id>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('movie/<int:movie_id>/rate/', views.set_rating, name='set_rating'),
    path('stream/<int:pk>/', views.stream_video, name='stream_video'),
]
