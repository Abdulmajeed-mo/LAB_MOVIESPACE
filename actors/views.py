
from django.shortcuts import render, get_object_or_404, redirect

from .models import Actor
from .forms import ActorForm



def actor_list(request):
    query = request.GET.get("q", "").strip()

    actors = Actor.objects.all()

    if query:
        actors = actors.filter(name__icontains=query)

    actors = actors.order_by("name")

    return render(
        request,
        "actors/actor_list.html",
        {
            "actors": actors,
            "query": query,
        }
    )


def actor_detail(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    movies = actor.movies.all()

    return render(
        request,
        "actors/actor_detail.html",
        {"actor": actor, "movies": movies}
    )


def actor_create(request):
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)

        if form.is_valid():
            actor = form.save()
            return redirect("actors:detail", actor_id=actor.id)
    else:
        form = ActorForm()

    return render(
        request,
        "actors/actor_form.html",
        {"form": form, "is_edit": False}
    )


def actor_update(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == "POST":
        form = ActorForm(
            request.POST,
            request.FILES,
            instance=actor
        )

        if form.is_valid():
            form.save()
            return redirect("actors:detail", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    return render(
        request,
        "actors/actor_form.html",
        {"form": form, "actor": actor, "is_edit": True}
    )


def actor_delete(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == "POST":
        actor.delete()
        return redirect("actors:list")

    return render(
        request,
        "actors/actor_confirm_delete.html",
        {"actor": actor}
    )
