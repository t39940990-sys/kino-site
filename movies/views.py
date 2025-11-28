from django.views.generic import ListView, DetailView
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseBadRequest
from django.db.models import Avg, Count
from .models import Movie, Favorite, Rating
from django.core.paginator import Paginator
from wsgiref.util import FileWrapper
import os
from django.conf import settings


class MovieListView(ListView):
    model = Movie
    template_name = 'movies/list.html'
    context_object_name = 'movies'
    paginate_by = 12


class MovieDetailView(DetailView):
    model = Movie
    template_name = 'movies/detail.html'
    context_object_name = 'movie'


@login_required
def upload_movie(request):
    if request.method == 'POST':
        title = request.POST.get('title')

        # простая валидация
        if not title:
            return HttpResponseBadRequest("Title is required")

        movie = Movie.objects.create(title=title)

        # обработка файлов
        if 'poster' in request.FILES:
            movie.poster = request.FILES['poster']
        if 'video' in request.FILES:
            movie.video_file = request.FILES['video']

        movie.save()
        return redirect('movies:detail', pk=movie.pk)

    return render(request, 'movies/upload.html')


@login_required
def toggle_favorite(request, movie_id):
    if request.method != 'POST':
        return HttpResponseBadRequest('Invalid method')

    movie = get_object_or_404(Movie, id=movie_id)
    fav, created = Favorite.objects.get_or_create(user=request.user, movie=movie)

    if not created:
        fav.delete()
        status = 'removed'
    else:
        status = 'added'

    count = movie.favorited_by.count()
    return JsonResponse({'status': status, 'favorites_count': count})


@login_required
def set_rating(request, movie_id):
    """
    Ожидается POST с полем 'value' (1-5).
    Возвращает JSON с обновлённым рейтингом.
    """
    if request.method != 'POST':
        return HttpResponseBadRequest('Invalid method')

    raw_value = request.POST.get('value')

    try:
        value = int(raw_value)
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Invalid rating value'}, status=400)

    if value < 1 or value > 5:
        return JsonResponse({'error': 'Value must be between 1 and 5'}, status=400)

    movie = get_object_or_404(Movie, pk=movie_id)

    # создать или обновить рейтинг пользователя
    rating, created = Rating.objects.update_or_create(
        user=request.user,
        movie=movie,
        defaults={'value': value}
    )

    # пересчёт среднего рейтинга
    agg = Rating.objects.filter(movie=movie).aggregate(
        avg=Avg('value'),
        count=Count('id')
    )

    avg = agg['avg'] or 0
    count = agg['count'] or 0

    # если есть поля avg_rating и ratings_count — обновим их
    if hasattr(movie, 'avg_rating') and hasattr(movie, 'ratings_count'):
        movie.avg_rating = round(avg, 2)
        movie.ratings_count = count
        movie.save(update_fields=['avg_rating', 'ratings_count'])

    return JsonResponse({
        'avg': round(avg, 2),
        'count': count,
        'user_value': value
    })


def stream_video(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    file_path = movie.video_file.path

    if not os.path.exists(file_path):
        return HttpResponseBadRequest('Video not found')

    response = FileWrapper(open(file_path, 'rb'))
    return response
