from rest_framework.routers import DefaultRouter

from .views import ProductViewSet, StockMovementViewSet

app_name = "inventory"

router = DefaultRouter()
router.register("products", ProductViewSet, basename="product")
router.register("movements", StockMovementViewSet, basename="movement")

urlpatterns = router.urls
