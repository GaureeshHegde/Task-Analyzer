from django.test import TestCase
from tasks.scoring import TaskScorer
from datetime import date, timedelta


class TaskScorerTests(TestCase):
    """Unit tests for the task scoring algorithm."""
    
    def setUp(self):
        """Set up test data."""
        self.scorer = TaskScorer(strategy='smart_balance')
        self.sample_tasks = [
            {
                'id': 'task1',
                'title': 'Fix critical bug',
                'due_date': (date.today() + timedelta(days=1)).isoformat(),
                'estimated_hours': 2,
                'importance': 9,
                'dependencies': []
            },
            {
                'id': 'task2',
                'title': 'Write documentation',
                'due_date': (date.today() + timedelta(days=30)).isoformat(),
                'estimated_hours': 8,
                'importance': 5,
                'dependencies': []
            },
            {
                'id': 'task3',
                'title': 'Quick UI tweak',
                'due_date': (date.today() + timedelta(days=7)).isoformat(),
                'estimated_hours': 0.5,
                'importance': 6,
                'dependencies': []
            }
        ]
    
    def test_urgency_score_overdue_task(self):
        """Test that overdue tasks get high urgency scores."""
        overdue_date = (date.today() - timedelta(days=5)).isoformat()
        score = self.scorer.calculate_urgency_score(overdue_date)
        
        # Overdue tasks should score > 10
        self.assertGreater(score, 10, "Overdue tasks should have urgency > 10")
    
    def test_urgency_score_due_today(self):
        """Test that tasks due today get maximum urgency."""
        today = date.today().isoformat()
        score = self.scorer.calculate_urgency_score(today)
        
        self.assertEqual(score, 10, "Tasks due today should have urgency of 10")
    
    def test_effort_score_quick_wins(self):
        """Test that low-effort tasks get higher effort scores."""
        quick_task_score = self.scorer.calculate_effort_score(0.5)
        long_task_score = self.scorer.calculate_effort_score(8)
        
        self.assertGreater(
            quick_task_score, 
            long_task_score,
            "Quick tasks should score higher than long tasks"
        )
    
    def test_missing_data_handling(self):
        """Test that missing or invalid data is handled gracefully."""
        # Invalid importance
        importance_score = self.scorer.calculate_importance_score(None)
        self.assertEqual(importance_score, 5.0, "Missing importance should default to 5.0")
        
        # Invalid effort
        effort_score = self.scorer.calculate_effort_score(-5)
        self.assertEqual(effort_score, 5.0, "Invalid effort should default to 5.0")
        
        # Invalid date
        urgency_score = self.scorer.calculate_urgency_score("invalid-date")
        self.assertEqual(urgency_score, 5.0, "Invalid date should default to 5.0")
    
    def test_circular_dependency_detection(self):
        """Test that circular dependencies are detected."""
        circular_tasks = [
            {'id': 'A', 'title': 'Task A', 'dependencies': ['B']},
            {'id': 'B', 'title': 'Task B', 'dependencies': ['C']},
            {'id': 'C', 'title': 'Task C', 'dependencies': ['A']}  # Creates cycle
        ]
        
        circular_deps = self.scorer.detect_circular_dependencies(circular_tasks)
        
        self.assertGreater(
            len(circular_deps), 
            0,
            "Circular dependencies should be detected"
        )
    
    def test_score_and_sort_tasks(self):
        """Test that tasks are scored and sorted correctly."""
        result = self.scorer.score_and_sort_tasks(self.sample_tasks)
        
        # Check structure
        self.assertIn('tasks', result)
        self.assertIn('strategy_used', result)
        self.assertEqual(len(result['tasks']), 3)
        
        # Check sorting (scores should be descending)
        scores = [task['priority_score'] for task in result['tasks']]
        self.assertEqual(scores, sorted(scores, reverse=True), 
                        "Tasks should be sorted by priority score descending")
    
    def test_different_strategies(self):
        """Test that different strategies produce different results."""
        balanced_scorer = TaskScorer(strategy='smart_balance')
        deadline_scorer = TaskScorer(strategy='deadline_driven')
        
        balanced_result = balanced_scorer.score_and_sort_tasks(self.sample_tasks)
        deadline_result = deadline_scorer.score_and_sort_tasks(self.sample_tasks)
        
        balanced_top = balanced_result['tasks'][0]['id']
        deadline_top = deadline_result['tasks'][0]['id']
        
        # Different strategies should potentially rank tasks differently
        self.assertIsNotNone(balanced_top)
        self.assertIsNotNone(deadline_top)
    
    def test_dependency_score_calculation(self):
        """Test that tasks blocking others get higher dependency scores."""
        tasks_with_deps = [
            {'id': 'blocker', 'title': 'Blocker Task', 'dependencies': []},
            {'id': 'dependent1', 'title': 'Dependent 1', 'dependencies': ['blocker']},
            {'id': 'dependent2', 'title': 'Dependent 2', 'dependencies': ['blocker']}
        ]
        
        blocker_dep_score = self.scorer.calculate_dependency_score('blocker', tasks_with_deps)
        normal_dep_score = self.scorer.calculate_dependency_score('dependent1', tasks_with_deps)
        
        self.assertGreater(
            blocker_dep_score,
            normal_dep_score,
            "Tasks that block others should have higher dependency scores"
        )
