from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate

User = get_user_model()  # ← gets CustomUser instead of default User

class SignupView(APIView):
    permission_classes = []  # Public endpoint

    def post(self, request):
        username = request.data.get('username')
        email    = request.data.get('email', '').strip().lower()
        password = request.data.get('password')

        # Basic validation
        if not username or not email or not password:
            return Response(
                {'error': 'Username, email and password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Only email needs to be unique now
        if User.objects.filter(email=email).exists():
            return Response(
                {'error': 'Email already exists'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create user using create_user (handles password hashing automatically)
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password  # ← no need for make_password(), create_user does it
        )

        return Response(
            {'message': 'Account created successfully!'},
            status=status.HTTP_201_CREATED
        )

        

class LoginView(APIView):
    permission_classes = []

    def post(self, request):
        email    = request.data.get('email', '').strip().lower()
        password = request.data.get('password', '')

        if not email or not password:
            return Response({'error': 'Email and password required'}, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(request, username=email, password=password)

        if not user:
            return Response({'error': 'Invalid email or password'}, status=status.HTTP_401_UNAUTHORIZED)

        refresh = RefreshToken.for_user(user)
        return Response({
            'access':   str(refresh.access_token),
            'refresh':  str(refresh),
            'email':    user.email,
            'username': user.username,
        })