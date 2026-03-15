from rest_framework import serializers
from ..models import File, Tracking
from applications.globals.models import Designation
from django.contrib.auth.models import User


class DesignationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Designation
        fields = ['id', 'name']


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username']   # Intentionally limited — never expose password/email


class FileSerializer(serializers.ModelSerializer):
    class Meta:
        model = File
        fields = ['id', 'subject', 'description', 'upload_date', 'upload_file', 'is_read', 'complete_flag']


class TrackingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tracking
        fields = ['id', 'file_id', 'receiver_id', 'receive_design', 'remarks', 'forward_date', 'is_read']
