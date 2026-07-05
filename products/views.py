from django.shortcuts import render

# Create your views here.

from rest_framework import generics, permissions
from .models import Product
from .serializers import ProductSerializer, ProductListSerializer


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


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET: Récupérer | PATCH: Modifier | DELETE: Supprimer (propriétaire)"""
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwner]


