from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import TaskAnalyzeRequestSerializer
from .scoring import TaskScorer


@api_view(['POST'])
def analyze_tasks(request):
    """
    POST /api/tasks/analyze/
    Accept a list of tasks and return them sorted by priority score.
    
    Request body:
    {
        "tasks": [
            {
                "title": "Fix login bug",
                "due_date": "2025-11-30",
                "estimated_hours": 3,
                "importance": 8,
                "dependencies": []
            },
            ...
        ],
        "strategy": "smart_balance"  // optional
    }
    """
    serializer = TaskAnalyzeRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {
                'error': 'Invalid input data',
                'details': serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    tasks = serializer.validated_data['tasks']
    strategy = serializer.validated_data.get('strategy', 'smart_balance')
    
    # Handle empty task list
    if not tasks:
        return Response(
            {
                'error': 'No tasks provided',
                'message': 'Please provide at least one task to analyze'
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Initialize scorer with chosen strategy
        scorer = TaskScorer(strategy=strategy)
        
        # Score and sort tasks
        result = scorer.score_and_sort_tasks(tasks)
        
        return Response({
            'tasks': result['tasks'],
            'total_tasks': len(result['tasks']),
            'strategy_used': result['strategy_used'],
            'circular_dependencies': result['circular_dependencies'],
            'has_circular_dependencies': len(result['circular_dependencies']) > 0
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {
                'error': 'Internal server error',
                'message': str(e)
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
def suggest_tasks(request):
    """
    POST /api/tasks/suggest/
    Return the top 3 tasks the user should work on today with explanations.
    
    Request body: Same as analyze_tasks
    """
    serializer = TaskAnalyzeRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {
                'error': 'Invalid input data',
                'details': serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    tasks = serializer.validated_data['tasks']
    strategy = serializer.validated_data.get('strategy', 'smart_balance')
    
    if not tasks:
        return Response(
            {
                'error': 'No tasks provided',
                'message': 'Please provide at least one task to analyze'
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        scorer = TaskScorer(strategy=strategy)
        top_tasks = scorer.suggest_top_tasks(tasks, count=3)
        
        # Add recommendation context
        suggestions = []
        for idx, task in enumerate(top_tasks, 1):
            suggestions.append({
                'rank': idx,
                'task': task,
                'recommendation': f"Priority #{idx}: {task['explanation']}"
            })
        
        return Response({
            'suggestions': suggestions,
            'strategy_used': strategy,
            'message': 'Top 3 recommended tasks for today'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {
                'error': 'Internal server error',
                'message': str(e)
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def health_check(request):
    """Simple health check endpoint."""
    return Response({
        'status': 'healthy',
        'message': 'Task Analyzer API is running'
    })
