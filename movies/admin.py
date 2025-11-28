from django.contrib import admin
from django.db.models import Avg, Count
from .models import Movie, Genre, Favorite, Rating

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'year', 'director', 'avg_rating_display', 'ratings_count_display')
    search_fields = ('title', 'director')
    list_filter = ('year', 'genres')

    # Оптимизация: аннотируем queryset, чтобы не делать N+1 запросов
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # предполагаем, что модель Rating связана через foreign key movie -> rating with related_name 'rating_set' or 'ratings'
        # если у тебя related_name='ratings' — поменяй 'rating__value' на 'ratings__value'
        return qs.annotate(_avg_rating=Avg('rating__value'), _ratings_count=Count('rating'))

    @admin.display(description='Avg rating')
    def avg_rating_display(self, obj):
        avg = getattr(obj, '_avg_rating', None)
        if avg is None:
            # fallback: вычислим напрямую
            agg = Rating.objects.filter(movie=obj).aggregate(a=Avg('value'))
            avg = agg['a'] or 0
        return round(avg or 0, 2)

    @admin.display(description='Ratings count')
    def ratings_count_display(self, obj):
        count = getattr(obj, '_ratings_count', None)
        if count is None:
            count = Rating.objects.filter(movie=obj).count()
        return count


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'created_at')


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'value', 'created_at')
