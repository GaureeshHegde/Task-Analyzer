from rest_framework import serializers
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    """Serializer for Task model with validation."""
    
    class Meta:
        model = Task
        fields = ['id', 'title', 'due_date', 'estimated_hours', 
                  'importance', 'dependencies', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def validate_importance(self, value):
        """Ensure importance is between 1 and 10."""
        if not 1 <= value <= 10:
            raise serializers.ValidationError(
                "Importance must be between 1 and 10"
            )
        return value
    
    def validate_estimated_hours(self, value):
        """Ensure estimated hours is positive."""
        if value <= 0:
            raise serializers.ValidationError(
                "Estimated hours must be greater than 0"
            )
        return value


class TaskInputSerializer(serializers.Serializer):
    """Serializer for analyzing tasks (doesn't need database)."""
    title = serializers.CharField(max_length=200)
    due_date = serializers.DateField()
    estimated_hours = serializers.FloatField(min_value=0.1)
    importance = serializers.IntegerField(min_value=1, max_value=10)
    dependencies = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )
    id = serializers.CharField(required=False)
    
    def validate(self, data):
        """Add id if not provided (use title as fallback)."""
        if 'id' not in data:
            data['id'] = data['title']
        return data


class TaskAnalyzeRequestSerializer(serializers.Serializer):
    """Serializer for the analyze endpoint request."""
    tasks = TaskInputSerializer(many=True)
    strategy = serializers.ChoiceField(
        choices=['smart_balance', 'deadline_driven', 'high_impact', 'fastest_wins'],
        default='smart_balance',
        required=False
    )
