from .forms import MovieForm, MovieImageForm, ReviewForm
from .models import Movie, MovieImage, Review
from django.views.decorators.http import require_POST
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Avg, Count

def movie_list(request):
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    age_rating = request.GET.get("age_rating", "")

    movies = Movie.objects.all()

    if query:
        movies = movies.filter(title__icontains=query)

    valid_categories = dict(Movie._meta.get_field("category").flatchoices)
    valid_age_ratings = dict(Movie._meta.get_field("age_rating").flatchoices)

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
        "categories": Movie._meta.get_field("category").choices,
        "age_ratings": Movie._meta.get_field("age_rating").choices,
    }

    return render(request, "movies/movie_list.html", context)



def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    
    rating_stats = Review.objects.filter(movie=movie).aggregate(
        average_rating=Avg("score"),
        reviews_count=Count("id"),
    )

    if request.method == "POST":
        review_form = ReviewForm(request.POST)

        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.save()

            return redirect("movies:detail", movie_id=movie.id)
    else:
        review_form = ReviewForm()

    context = {
        "movie": movie,
        "cast": movie.cast.all(),
        "gallery": movie.gallery.all(),
        "reviews": movie.reviews.order_by("-created_at", "-id"),
        "image_form": MovieImageForm(),
        "review_form": review_form,
        "average_rating": rating_stats["average_rating"],
        "reviews_count": rating_stats["reviews_count"],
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
        {
            "form": form,
            "movie": movie,
            "is_edit": True,
            "gallery": movie.gallery.all(),
            "image_form": MovieImageForm(),
        }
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



@require_POST
def movie_image_add(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    form = MovieImageForm(request.POST, request.FILES)

    if form.is_valid():
        movie_image = form.save(commit=False)
        movie_image.movie = movie
        movie_image.save()

    return redirect("movies:update", movie_id=movie.id)


@require_POST
def movie_image_delete(request, movie_id, image_id):
    movie = get_object_or_404(Movie, id=movie_id)

    movie_image = get_object_or_404(
        MovieImage,
        id=image_id,
        movie=movie
    )

    movie_image.delete()

    return redirect("movies:update", movie_id=movie.id)




