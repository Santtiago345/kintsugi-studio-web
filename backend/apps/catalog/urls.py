from rest_framework.routers import DefaultRouter

from .views import ProfessionalViewSet, ServiceCategoryViewSet, ServiceViewSet

router = DefaultRouter()
router.register("categories", ServiceCategoryViewSet, basename="category")
router.register("services", ServiceViewSet, basename="service")
router.register("professionals", ProfessionalViewSet, basename="professional")

urlpatterns = router.urls
