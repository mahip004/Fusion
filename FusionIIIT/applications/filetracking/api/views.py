from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from ..selectors import get_designations_startswith, get_users_startswith
from .serializers import DesignationSerializer, UserSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def autocomplete_designation(request):
    """GET /api/autocomplete/designation/?q=<prefix>"""
    q = request.query_params.get('q', '')
    qs = get_designations_startswith(q)[:20]
    return Response(DesignationSerializer(qs, many=True).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def autocomplete_user(request):
    """GET /api/autocomplete/user/?q=<prefix>"""
    q = request.query_params.get('q', '')
    qs = get_users_startswith(q)[:20]
    return Response(UserSerializer(qs, many=True).data)
