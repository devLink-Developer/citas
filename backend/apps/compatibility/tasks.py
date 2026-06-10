from config.celery import app


@app.task
def generate_match_suggestions(user_id: str):
    from django.contrib.auth import get_user_model

    from apps.compatibility.scoring import generate_suggestions_for_user

    user = get_user_model().objects.get(id=user_id)
    return [str(suggestion.id) for suggestion in generate_suggestions_for_user(user)]
