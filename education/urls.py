from django.urls import path
# from .views import RegisterStudentView, CourseListView, EnrollView

# urlpatterns = [
#     path("register/", RegisterStudentView.as_view()),
#     path("courses/", CourseListView.as_view()),
#     path("enroll/", EnrollView.as_view()),
# ]

from django.urls import path
from .views import RegisterAPIView, EnrollAPIView, CourseListAPIView

urlpatterns = [
    path("register/", RegisterAPIView.as_view()),
    path("enroll/", EnrollAPIView.as_view()),
    path("courses/", CourseListAPIView.as_view()),
]