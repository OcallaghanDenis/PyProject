from django.urls import path

from .views import (
    MutargyListView,
    arverezoi_panel,
    close_auction,
    elerhetoseg,
    home,
    licitalas,
    login_view,
    logout_view,
    munkatarsak,
    profil,
    register_view,
    start_auction,
    velemeny,
)

urlpatterns = [
    path("", home, name="home"),
    path("mutargyak/", MutargyListView.as_view(), name="mutargyak"),
    path("licitalas/<int:mutargy_id>/", licitalas, name="licitalas"),
    path("register/", register_view, name="register"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("munkatarsak/", munkatarsak, name="munkatarsak"),
    path("velemeny/", velemeny, name="velemeny"),
    path("elerhetoseg/", elerhetoseg, name="elerhetoseg"),
    path("arverezes/", arverezoi_panel, name="arverezoi_panel"),
    path("arverezes/start/<int:mutargy_id>/", start_auction, name="start_auction"),
    path("arverezes/close/<int:mutargy_id>/", close_auction, name="close_auction"),
    path("profil/", profil, name="profil"),
]
