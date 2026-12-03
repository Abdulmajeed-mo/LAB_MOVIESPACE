
from django.shortcuts import render, get_object_or_404, redirect

from .models import Movie
from .forms import MovieForm


def movie_list(request):
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    age_rating = request.GET.get("age_rating", "")

    movies = Movie.objects.all()

    if query:
        movies = movies.filter(title__icontains=query)

    valid_categories = dict(Movie.CATEGORY_CHOICES)
    valid_age_ratings = dict(Movie.AGE_RATING_CHOICES)

    if category in valid_categories:
        movies = movies.filter(category=category)

    if age_rating in valid_age_ratings:
        movies = movies.filter(age_rating=age_rating)

    movies = movies.order_by("-release_year", "-id")

    context = {
        "movies": movies,
        "query": query,
        "selected_category": category,
        "selected_age_rating": age_rating,
        "categories": Movie.CATEGORY_CHOICES,
        "age_ratings": Movie.AGE_RATING_CHOICES,
    }

    return render(request, "movies/movie_list.html", context)


def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    cast = movie.cast.all()
    gallery = movie.gallery.all()
    reviews = movie.reviews.order_by("-created_at", "-id")

    context = {
        "movie": movie,
        "cast": cast,
        "gallery": gallery,
        "reviews": reviews,
    }

    return render(request, "movies/movie_detail.html", context)

def movie_create(request):
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)

        if form.is_valid():
            movie = form.save()
            return redirect("movies:detail", movie_id=movie.id)
    else:
        form = MovieForm()

    return render(
        request,
        "movies/movie_form.html",
        {"form": form, "is_edit": False}
    )

def movie_update(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        form = MovieForm(
            request.POST,
            request.FILES,
            instance=movie
        )

        if form.is_valid():
            form.save()
            return redirect("movies:detail", movie_id=movie.id)
    else:
        form = MovieForm(instance=movie)

    return render(
        request,
        "movies/movie_form.html",
        {"form": form, "movie": movie, "is_edit": True}
    )

def movie_delete(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        movie.delete()
        return redirect("movies:list")

    return render(
        request,
        "movies/movie_confirm_delete.html",
        {"movie": movie}
    )