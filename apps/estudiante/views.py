from django.shortcuts import render
from django.db import transaction
from django.db.models import ProtectedError
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.viewsets import ModelViewSet
from .serializer import RegisterSerializer, EstudianteSerializer
from .models import User, EstudianteModel
from .throttle import Estudiante

# Create your views here.


class RegisterViewRole(ModelViewSet):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer


@api_view(['GET'])
def post(request):
    email = request.data.get('email')
    password = request.data.get('password')

    user = authenticate(
            email = email, 
            password = password
        )

    if user is None:
        return Response({'Error':'Credenciales invalidas'}, status=status.HTTP_400_BAD_REQUEST)
    
    refresh = RefreshToken.for_user(user)

    response = Response({'Mensaje':'Login Exitoso'})


    response.set_cookie(
        key='access_token',
        value=str(refresh.access_token),
        httponly=True,
        secure=False,
        samesite='Lax',
        max_age=1800 #30 minutos
    )

    response.set_cookie(
        key='refresh_token',
        value=str(refresh),
        httponly=True,
        secure=False,
        samesite='Lax',
        max_age=3600 #1 hora
    )
    
    return response

@api_view(['POST'])
def logout_post(request):
    response = Response({'Mensaje':'Logout Exitoso'})

    response.delete_cookie('access_token')
    response.delete_cookie('refresh_token')

    return Response

@api_view(['POST'])
def refresh_post(request):
    refresh_token = request.COOKIES.get('refresh_token')

    if refresh_token is None:
        return Response({
            'Error':'Falta el token de autorizacion'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    try:
        refresh = RefreshToken(refresh_token)
        
        new_access_token = refresh.access_token

        response = Response({
            'mensaje':'Token Refrescado'
        }, status=status.HTTP_200_OK)

        response.set_cookie(
            key='access_token',
            value=str(new_access_token),
            httponly=True,
            secure='Lax',
            max_age=86400

        )
        return response
    except Exception:
        return Response({
            'Error': 'Token refresh invalido'
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET','POST'])
@throttle_classes([Estudiante])
@permission_classes([IsAuthenticated])
def studen_list(request):
    if request.method=='GET':
        try:
            estudiante = EstudianteModel.objects.all()
            serializer = EstudianteSerializer(estudiante, many = True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'Error':'Error de registro', 'detalle':str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

    if request.method=='POST':
        try:
            with transaction.atomic():
                serializer = EstudianteSerializer(data=request.data)
                if serializer.is_valid():
                    serializer.save()
                    return Response({'Mensaje':'Creado'}, status=status.HTTP_201_CREATED)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'Respuesta':'Errorr interno del servidor', 'detalle':str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
