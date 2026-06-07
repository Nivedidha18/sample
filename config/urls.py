"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add the view:  from my_app import views
    2. Add URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add the import:  from other_app.views import Home
    2. Add URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from core import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.hub_page, name="hub"),
    path("hub/", views.hub_page, name="hub"),
    path("sim/", views.sim_page, name="sim"),
    path("results/", views.results_page, name="results"),
    path("account/", views.account_page, name="account"),
    path("api/auth/login/", views.auth_login, name="auth_login"),
    path("api/sim/access/", views.sim_access, name="sim_access"),
    path("payment/create-intent/", views.create_payment_intent, name="create_payment_intent"),
    path("payment/confirm/", views.confirm_payment, name="confirm_payment"),
    path("payment/submit-dummy/", views.payment_submit_dummy, name="payment_submit_dummy"),
    path("payment/return/", views.payment_return, name="payment_return"),
]