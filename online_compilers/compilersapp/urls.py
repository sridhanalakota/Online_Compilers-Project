from django.urls import path

from .views import (
    compiler_view,
    dashboard_view,
    judge_api_languages,
    judge_api_result,
    judge_api_submit,
    login_view,
    logout_view,
    register_view,
)

urlpatterns = [
    path('', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('compiler/', compiler_view, name='compiler'),

    # Judge0 API endpoints
    path('api/judge/languages/', judge_api_languages, name='judge_api_languages'),
    path('api/judge/submit/', judge_api_submit, name='judge_api_submit'),
    path('api/judge/result/<str:token>/', judge_api_result, name='judge_api_result'),

    path('logout/', logout_view, name='logout'),
]
