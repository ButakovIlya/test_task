from django.apps import AppConfig


class PayoutsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "payouts"

    def ready(self) -> None:
        from payouts.container import container
        from payouts.presentation.api import views as api_views

        container.wire(modules=[api_views])
