"""Django urlpatterns declaration for tacacs_manager app."""

from django.templatetags.static import static
from django.urls import path
from django.views.generic import RedirectView
from nautobot.apps.urls import NautobotUIViewSetRouter

from tacacs_manager import views

app_name = "tacacs_manager"
router = NautobotUIViewSetRouter()
router.register("servers", views.TacacsServerUIViewSet)
router.register("groups", views.TacacsGroupUIViewSet)
router.register("profiles", views.TacacsProfileUIViewSet)
router.register("users", views.TacacsUserUIViewSet)
router.register("clients", views.TacacsClientUIViewSet)
router.register("rules", views.TacacsRuleUIViewSet)

urlpatterns = [
    path("docs/", RedirectView.as_view(url=static("tacacs_manager/docs/index.html")), name="docs"),
]

urlpatterns += router.urls
