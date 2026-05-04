# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from .models import Student, Course, Enrollment
# from .serializers import CourseSerializer


# class RegisterStudentView(APIView):

#     def post(self, request):
#         data = request.data

#         student, created = Student.objects.get_or_create(
#             telegram_id=data["telegram_id"],
#             defaults={
#                 "full_name": data["full_name"],
#                 "username": data.get("username"),
#                 "phone": data["phone"],
#             }
#         )

#         return Response({"success": True})


# class CourseListView(APIView):

#     def get(self, request):
#         courses = Course.objects.filter(is_active=True)
#         serializer = CourseSerializer(courses, many=True)
#         return Response(serializer.data)


# class EnrollView(APIView):

#     def post(self, request):
#         telegram_id = request.data["telegram_id"]
#         course_id = request.data["course_id"]

#         student = Student.objects.get(telegram_id=telegram_id)
#         course = Course.objects.get(id=course_id)

#         Enrollment.objects.create(student=student, course=course)

#         return Response({"success": True})


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import StudentRegisterSerializer, EnrollmentSerializer, CourseSerializer
from .models import Course, Student, Enrollment
from rest_framework.generics import ListAPIView


class RegisterAPIView(APIView):

    def post(self, request):
        telegram_id = request.data.get("telegram_id")

        # Duplicate — mavjud bo'lsa ham 200 qaytaramiz
        existing = Student.objects.filter(telegram_id=telegram_id).first()
        if existing:
            return Response(
                {"message": "Already registered", "student_id": existing.id},
                status=status.HTTP_200_OK,
            )

        serializer = StudentRegisterSerializer(data=request.data)
        if serializer.is_valid():
            student = serializer.save()
            return Response(
                {"message": "Student registered successfully", "student_id": student.id},
                status=status.HTTP_200_OK,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EnrollAPIView(APIView):

    def post(self, request):
        serializer = EnrollmentSerializer(data=request.data)

        if serializer.is_valid():
            enrollment = serializer.save()

            return Response(
                {
                    "message": "Enrollment created",
                    "enrollment_id": enrollment.id
                },
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CourseListAPIView(ListAPIView):
    queryset = Course.objects.filter(is_active=True)
    serializer_class = CourseSerializer