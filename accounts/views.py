from rest_framework import generics, permissions, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import exception_handler
from .models import User
from .serializers import RegisterSerializer, ProfileSerializer


def custom_exception_handler(exc, context):
    """Handler personnalisé pour les exceptions avec messages d'erreur clairs"""
    response = exception_handler(exc, context)

    if response is not None:
        custom_response_data = {
            'error': 'Validation failed',
            'details': response.data,
            'status_code': response.status_code
        }
        response.data = custom_response_data

    return response


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {
                    'message': 'Compte créé avec succès',
                    'user': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email
                    }
                },
                status=status.HTTP_201_CREATED
            )
        return Response(
            {
                'error': 'Validation failed',
                'details': serializer.errors,
                'status_code': status.HTTP_400_BAD_REQUEST
            },
            status=status.HTTP_400_BAD_REQUEST
        )


class ProfileView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

    def retrieve(self, request, *args, **kwargs):
        user = self.get_object()
        serializer = self.get_serializer(user)
        return Response(
            {
                'message': 'Profil récupéré avec succès',
                'user': serializer.data
            },
            status=status.HTTP_200_OK
            )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        user = self.get_object()
        serializer = self.get_serializer(user, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {
                    'message': 'Profil mis à jour avec succès',
                    'user': serializer.data
                },
                status=status.HTTP_200_OK
            )
        return Response(
            {
                'error': 'Validation failed',
                'details': serializer.errors,
                'status_code': status.HTTP_400_BAD_REQUEST
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        user.delete()
        return Response(
            {
                'message': 'Compte supprimé avec succès'
            },
            status=status.HTTP_204_NO_CONTENT
        )