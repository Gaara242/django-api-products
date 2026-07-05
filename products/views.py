from django.shortcuts import render

# Create your views here.

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import exception_handler
from .models import Product
from .serializers import ProductSerializer, ProductListSerializer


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


class IsOwner(permissions.BasePermission):
    """Seul le propriétaire peut modifier/supprimer un produit"""
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.owner == request.user


class ProductListCreateView(generics.ListCreateAPIView):
    """GET: Lister tous les produits | POST: Créer un produit (authentifié)"""
    queryset = Product.objects.all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ProductListSerializer
        return ProductSerializer
    
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(
            {
                'message': 'Liste des produits récupérée avec succès',
                'count': queryset.count(),
                'products': serializer.data
            },
            status=status.HTTP_200_OK
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            return Response(
                {
                    'message': 'Produit créé avec succès',
                    'product': serializer.data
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


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET: Récupérer | PATCH: Modifier | DELETE: Supprimer (propriétaire)"""
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwner]

    def retrieve(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance)
            return Response(
                {
                    'message': 'Produit récupéré avec succès',
                    'product': serializer.data
                },
                status=status.HTTP_200_OK
            )
        except Product.DoesNotExist:
            return Response(
                {
                    'error': 'Produit non trouvé',
                    'details': 'Le produit demandé n\'existe pas',
                    'status_code': status.HTTP_404_NOT_FOUND
                },
                status=status.HTTP_404_NOT_FOUND
            )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            self.perform_update(serializer)
            return Response(
                {
                    'message': 'Produit mis à jour avec succès',
                    'product': serializer.data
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
        try:
            instance = self.get_object()
            self.perform_destroy(instance)
            return Response(
                {
                    'message': 'Produit supprimé avec succès'
                },
                status=status.HTTP_204_NO_CONTENT
            )
        except Product.DoesNotExist:
            return Response(
                {
                    'error': 'Produit non trouvé',
                    'details': 'Le produit demandé n\'existe pas',
                    'status_code': status.HTTP_404_NOT_FOUND
                },
                status=status.HTTP_404_NOT_FOUND
            )


