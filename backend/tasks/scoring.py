from datetime import date, timedelta
from typing import List, Dict, Any
import math


class TaskScorer:
    """
    Intelligent task scoring system that calculates priority based on:
    - Urgency (days until due date)
    - Importance (user-provided 1-10 scale)
    - Effort (estimated hours - quick wins prioritized)
    - Dependencies (tasks blocking other tasks)
    """
    
    # Strategy weight configurations
    STRATEGIES = {
        'smart_balance': {
            'urgency': 0.3,
            'importance': 0.3,
            'effort': 0.2,
            'dependencies': 0.2
        },
        'deadline_driven': {
            'urgency': 0.7,
            'importance': 0.2,
            'effort': 0.05,
            'dependencies': 0.05
        },
        'high_impact': {
            'urgency': 0.1,
            'importance': 0.7,
            'effort': 0.1,
            'dependencies': 0.1
        },
        'fastest_wins': {
            'urgency': 0.2,
            'importance': 0.2,
            'effort': 0.5,
            'dependencies': 0.1
        }
    }
    
    def __init__(self, strategy: str = 'smart_balance'):
        """Initialize scorer with a specific strategy."""
        if strategy not in self.STRATEGIES:
            raise ValueError(f"Invalid strategy. Choose from: {list(self.STRATEGIES.keys())}")
        self.strategy = strategy
        self.weights = self.STRATEGIES[strategy]
    
    def calculate_urgency_score(self, due_date_str: str) -> float:
        """
        Calculate urgency score based on days until due date.
        NOW WITH WEEKEND INTELLIGENCE - skips weekends when calculating business days.
        - Overdue tasks get very high scores (>10)
        - Soon-due tasks get high scores
        - Far-future tasks get lower scores
        """
        try:
            if isinstance(due_date_str, date):
                due_date = due_date_str
            else:
                due_date = date.fromisoformat(due_date_str)
            
            today = date.today()
            
            # Calculate business days (excluding weekends)
            business_days = self._count_business_days(today, due_date)
            days_until_due = (due_date - today).days  # Keep calendar days for reference
            
            # Overdue tasks - exponential penalty
            if business_days < 0:
                return 10 + min(abs(business_days) * 0.5, 10)  # Cap at 20
            
            # Due today or on weekend (treat weekend as urgent)
            if business_days == 0 or (days_until_due <= 2 and self._is_weekend(due_date)):
                return 10
            
            # Due within a work week (5 business days) - high urgency
            if business_days <= 5:
                return 10 - (business_days * 0.6)
            
            # Due within two work weeks (10 business days) - moderate urgency
            if business_days <= 10:
                return 7 - ((business_days - 5) / 5 * 3)
            
            # Due within a month (20 business days) - low-moderate urgency
            if business_days <= 20:
                return 4 - ((business_days - 10) / 10 * 2)
            
            # Far future - low urgency
            return max(1, 2 - (business_days - 20) / 20)
            
        except (ValueError, TypeError):
            # Invalid date - return neutral score
            return 5.0
    
    def _is_weekend(self, date_obj: date) -> bool:
        """Check if a date falls on weekend (Saturday=5, Sunday=6)."""
        return date_obj.weekday() >= 5
    
    def _count_business_days(self, start_date: date, end_date: date) -> int:
        """
        Count business days between two dates (excluding weekends).
        Negative if end_date is before start_date.
        """
        if start_date > end_date:
            # Count backwards for overdue tasks
            return -self._count_business_days(end_date, start_date)
        
        business_days = 0
        current_date = start_date
        
        while current_date < end_date:
            current_date += timedelta(days=1)
            if not self._is_weekend(current_date):
                business_days += 1
        
        return business_days    

    
    def calculate_importance_score(self, importance: int) -> float:
        """
        Direct mapping of user-provided importance (1-10).
        Validates and handles missing data.
        """
        try:
            importance = int(importance)
            if 1 <= importance <= 10:
                return float(importance)
            return 5.0  # Default to medium if out of range
        except (ValueError, TypeError):
            return 5.0
    
    def calculate_effort_score(self, estimated_hours: float) -> float:
        """
        Inverse relationship - lower effort = higher score (quick wins).
        Uses logarithmic scale to avoid extreme values.
        """
        try:
            hours = float(estimated_hours)
            if hours <= 0:
                return 5.0
            
            # Quick tasks (< 1 hour) get high scores
            if hours < 1:
                return 10
            
            # Use inverse logarithmic scale
            # 1 hour = 9, 2 hours = 8, 4 hours = 7, 8 hours = 6, etc.
            score = 10 - math.log2(hours)
            return max(1, min(10, score))
            
        except (ValueError, TypeError):
            return 5.0
    
    def calculate_dependency_score(self, task_id: Any, all_tasks: List[Dict]) -> float:
        """
        Calculate how many other tasks depend on this one.
        Tasks that block others should be prioritized.
        """
        dependent_count = 0
        
        for task in all_tasks:
            dependencies = task.get('dependencies', [])
            if task_id in dependencies:
                dependent_count += 1
        
        # Each dependent task adds 2 points, capped at 10
        return min(10, dependent_count * 2)
    
    def detect_circular_dependencies(self, tasks: List[Dict]) -> List[str]:
        """
        Detect circular dependencies using DFS.
        Returns list of task IDs involved in cycles.
        """
        # Build adjacency list
        graph = {}
        for task in tasks:
            task_id = task.get('id', task.get('title'))
            graph[task_id] = task.get('dependencies', [])
        
        visited = set()
        rec_stack = set()
        cycles = []
        
        def dfs(node, path):
            if node in rec_stack:
                # Found a cycle
                cycle_start = path.index(node)
                cycles.extend(path[cycle_start:])
                return True
            
            if node in visited:
                return False
            
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in graph.get(node, []):
                if dfs(neighbor, path + [neighbor]):
                    return True
            
            rec_stack.remove(node)
            return False
        
        for task_id in graph:
            if task_id not in visited:
                dfs(task_id, [task_id])
        
        return list(set(cycles))
    
    def calculate_priority_score(self, task: Dict, all_tasks: List[Dict]) -> Dict:
        """
        Calculate comprehensive priority score for a task.
        Returns task with added score and explanation.
        """
        task_id = task.get('id', task.get('title'))
        
        # Calculate individual component scores
        urgency = self.calculate_urgency_score(task.get('due_date', ''))
        importance = self.calculate_importance_score(task.get('importance', 5))
        effort = self.calculate_effort_score(task.get('estimated_hours', 1))
        dependencies = self.calculate_dependency_score(task_id, all_tasks)
        
        # Calculate weighted final score
        final_score = (
            self.weights['urgency'] * urgency +
            self.weights['importance'] * importance +
            self.weights['effort'] * effort +
            self.weights['dependencies'] * dependencies
        )
        
        # Generate explanation
        explanation = self._generate_explanation(
            urgency, importance, effort, dependencies, task
        )
        
        return {
            **task,
            'priority_score': round(final_score, 2),
            'score_breakdown': {
                'urgency': round(urgency, 2),
                'importance': round(importance, 2),
                'effort': round(effort, 2),
                'dependencies': round(dependencies, 2)
            },
            'explanation': explanation
        }
    
    def _generate_explanation(self, urgency, importance, effort, 
                            dependencies, task) -> str:
        """Generate human-readable explanation for the score."""
        reasons = []
        
        # Urgency reasoning
        if urgency > 10:
            reasons.append("OVERDUE")
        elif urgency >= 9:
            reasons.append("Due very soon")
        elif urgency < 3:
            reasons.append("Not urgent")
        
        # Importance reasoning
        if importance >= 8:
            reasons.append("High importance")
        elif importance <= 3:
            reasons.append("Low importance")
        
        # Effort reasoning
        if effort >= 9:
            reasons.append("Quick win")
        elif effort <= 4:
            reasons.append("Large effort required")
        
        # Dependencies reasoning
        if dependencies >= 4:
            reasons.append("Blocks other tasks")
        
        return " | ".join(reasons) if reasons else "Balanced priority"
    
    def score_and_sort_tasks(self, tasks: List[Dict]) -> Dict:
        """
        Score all tasks and return sorted by priority.
        Includes circular dependency detection.
        """
        # Detect circular dependencies
        circular_deps = self.detect_circular_dependencies(tasks)
        
        # Score all tasks
        scored_tasks = [
            self.calculate_priority_score(task, tasks)
            for task in tasks
        ]
        
        # Sort by priority score (descending)
        scored_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
        
        return {
            'tasks': scored_tasks,
            'circular_dependencies': circular_deps,
            'strategy_used': self.strategy
        }
    
    def suggest_top_tasks(self, tasks: List[Dict], count: int = 3) -> List[Dict]:
        """
        Suggest top N tasks to work on with detailed explanations.
        """
        result = self.score_and_sort_tasks(tasks)
        top_tasks = result['tasks'][:count]
        
        return top_tasks
