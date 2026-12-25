"""URL routes for the ticket app."""

from rest_framework.routers import DefaultRouter

from ticket.views import TicketViewSet, UserViewSet

app_name = "ticket"

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("tickets", TicketViewSet, basename="ticket")

urlpatterns = router.urls
