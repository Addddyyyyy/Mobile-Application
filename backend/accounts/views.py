from django.contrib.auth import authenticate
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import User
from .permissions import IsStaffRole
from .serializers import LoginSerializer, RegisterSerializer, StaffSerializer, UserSerializer


def _auth_payload(user):
    Token.objects.filter(user=user).delete()
    token = Token.objects.create(user=user)
    return {"token": token.key, "user": UserSerializer(user).data}


class RegisterView(generics.CreateAPIView):
    """Student self-registration. Staff accounts are created by an administrator."""
    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(_auth_payload(user), status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    @extend_schema(request=LoginSerializer, responses={200: dict})
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request, **serializer.validated_data)
        if user is None or not user.is_active:
            raise ValidationError({"non_field_errors": ["Invalid username or password."]})
        return Response(_auth_payload(user))


class LogoutView(APIView):
    @extend_schema(request=None, responses={204: None})
    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_object(self):
        return self.request.user


class StaffListView(generics.ListAPIView):
    """Records personnel that requests can be assigned to."""
    permission_classes = [IsStaffRole]
    serializer_class = StaffSerializer
    pagination_class = None
    queryset = User.objects.filter(role__in=["records", "admin"], is_active=True).order_by("first_name", "username")
