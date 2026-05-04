from rest_framework import serializers
from .models import Student, Course, Enrollment


class StudentRegisterSerializer(serializers.ModelSerializer):

    class Meta:
        model = Student
        fields = [
            "telegram_id",
            "full_name",
            "username",
            "phone",
            "job_status",
            "age",
        ]

    def create(self, validated_data):
        student, created = Student.objects.update_or_create(
            telegram_id=validated_data["telegram_id"],
            defaults=validated_data
        )
        return student


class EnrollmentSerializer(serializers.Serializer):
    telegram_id = serializers.IntegerField()
    course_id = serializers.IntegerField()
    day_preference = serializers.CharField()
    time_preference = serializers.CharField()

    def validate(self, attrs):
        try:
            student = Student.objects.get(telegram_id=attrs["telegram_id"])
        except Student.DoesNotExist:
            raise serializers.ValidationError("Student not found")

        try:
            course = Course.objects.get(id=attrs["course_id"], is_active=True)
        except Course.DoesNotExist:
            raise serializers.ValidationError("Course not found")

        attrs["student"] = student
        attrs["course"] = course
        return attrs

    def create(self, validated_data):
        return Enrollment.objects.create(
            student=validated_data["student"],
            course=validated_data["course"],
            day_preference=validated_data["day_preference"],
            time_preference=validated_data["time_preference"],
        )

class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "name", "price"]