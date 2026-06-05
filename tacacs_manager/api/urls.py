"""REST API URL routing for the TACACS Manager app."""

from nautobot.apps.api import OrderedDefaultRouter

from tacacs_manager.api import views

router = OrderedDefaultRouter(view_name="TACACS Manager")
router.register("servers", views.TacacsServerViewSet)
router.register("groups", views.TacacsGroupViewSet)
router.register("profiles", views.TacacsProfileViewSet)
router.register("users", views.TacacsUserViewSet)
router.register("clients", views.TacacsClientViewSet)
router.register("rules", views.TacacsRuleViewSet)

app_name = "tacacs_manager-api"
urlpatterns = router.urls
