from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from .models import ShiftCode
from .serializers import GenerateShiftCodeSerializer, ShiftCodeLoginSerializer, UserSerializer
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

class GenerateShiftCodeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = GenerateShiftCodeSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            role = serializer.validated_data['role']

            try:
                user = User.objects.get(username=username, role=role, restaurant=request.user.restaurant)
            except User.DoesNotExist:
                return Response({'detail': 'User with this username and role not found in your restaurant.'}, status=status.HTTP_404_NOT_FOUND)

            # Invalidate any existing shift codes for this user
            ShiftCode.objects.filter(user=user).delete()

            shift_code = ShiftCode.objects.create(user=user)
            return Response({'code': shift_code.code}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ShiftCodeLoginView(APIView):
    def post(self, request):
        serializer = ShiftCodeLoginSerializer(data=request.data)
        if serializer.is_valid():
            code = serializer.validated_data['code']
            try:
                shift_code = ShiftCode.objects.get(code=code)
            except ShiftCode.DoesNotExist:
                return Response({'detail': 'Invalid shift code.'}, status=status.HTTP_400_BAD_REQUEST)

            if not shift_code.is_valid():
                shift_code.delete() # Delete expired code
                return Response({'detail': 'Shift code expired.'}, status=status.HTTP_400_BAD_REQUEST)

            user = shift_code.user
            refresh = RefreshToken.for_user(user)

            # Delete the used shift code
            shift_code.delete()

            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
