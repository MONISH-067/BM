from django.contrib import admin
from django.urls import include, path
from market import views
from Security import auth

urlpatterns = [
    path("accounts/", include("allauth.urls")),
    path("", views.home, name="home"),
    path("pricing/<int:position>/", views.pricing, name="tier"),
    path("sign-in/", views.signin, name="account_login"),
    path("sign-in/preview/", views.preview, name="preview"),
    path("verify/", auth.verify, name="verify"),
    path("verify/authenticator/", auth.staff_verify, name="staff_verify"),
    path("account/", views.account, name="account"),
    path("sign-out/", views.signout, name="signout"),
    path("support/", views.support, name="support"),
    path("policies/<slug:slug>/", views.policy, name="policy"),
    path("admin/login/", views.signin),
    path("admin/", admin.site.urls),
]
