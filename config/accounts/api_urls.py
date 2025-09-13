from django.urls import path
from .api_views import GenerateShiftCodeView, ShiftCodeLoginView

urlpatterns = [
    path('generate-shift-code/', GenerateShiftCodeView.as_view(), name='generate_shift_code'),
    path('shift-code-login/', ShiftCodeLoginView.as_view(), name='shift_code_login'),
]