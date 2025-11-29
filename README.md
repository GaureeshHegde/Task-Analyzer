# Smart Task Analyzer

An intelligent task management system that scores and prioritizes tasks based on multiple factors including urgency, importance, effort, and dependencies.

## 🚀 Features

- **Intelligent Priority Scoring**: Multi-factor algorithm considering urgency, importance, effort, and dependencies
- **Multiple Sorting Strategies**: Smart Balance, Deadline Driven, High Impact, and Fastest Wins
- **Circular Dependency Detection**: Automatically detects and warns about circular dependencies using DFS
- **Flexible Input**: Add tasks individually or bulk import via JSON
- **Visual Priority Indicators**: Color-coded task cards (High/Medium/Low priority)
- **Score Breakdown**: Detailed explanation of how each task's priority is calculated
- **Top 3 Suggestions**: Get AI-powered recommendations for what to work on next

## 📋 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or download the repository**
cd task-analyzer


2. **Set up Python virtual environment**
cd backend
python -m venv venv

Activate virtual environment
Windows:
venv\Scripts\activate

Linux/Mac:
source venv/bin/activate


3. **Install dependencies**
pip install -r requirements.txt


4. **Run database migrations**
python manage.py makemigrations
python manage.py migrate


5. **Start the Django development server**
python manage.py runserver


The API will be available at `http://127.0.0.1:8000/`

6. **Open the frontend**
- Open `frontend/index.html` in your web browser
- Start adding and analyzing tasks!

## 🧪 Running Tests

cd backend
python manage.py test


All 8 unit tests should pass, covering:
- Urgency scoring (overdue tasks, due today)
- Effort scoring (quick wins prioritization)
- Missing/invalid data handling
- Circular dependency detection
- Task sorting functionality
- Different strategy behaviors
- Dependency score calculation

## 🎯 Algorithm Explanation

### Priority Scoring Formula

The core algorithm calculates a weighted priority score for each task:

Priority Score = (w1 × Urgency) + (w2 × Importance) + (w3 × Effort) + (w4 × Dependencies)


### Component Calculations

#### 1. Urgency Score (0-20 scale)
- **Overdue tasks**: Score > 10, with exponential penalties (up to 20)
- **Due today**: Score = 10
- **Due within 7 days**: Score decreases from 10 to 7
- **Due within 30 days**: Score decreases from 7 to 3
- **Far future**: Score approaches 1

**Rationale**: Overdue tasks need immediate attention, so they receive disproportionately high scores. The exponential decay ensures recent deadlines are prioritized.

#### 2. Importance Score (1-10 scale)
- Direct mapping from user input
- Validates range and defaults to 5 for invalid data

**Rationale**: User-defined importance reflects business value and should directly influence priority.

#### 3. Effort Score (1-10 scale, inverse)
- Uses inverse logarithmic scale
- Quick tasks (< 1 hour) = 10
- Longer tasks receive progressively lower scores
- Formula: `10 - log2(hours)`

**Rationale**: "Quick wins" provide momentum and clear blockers. The logarithmic scale prevents extreme penalties for large tasks.

#### 4. Dependencies Score (0-10 scale)
- +2 points for each task that depends on this one
- Capped at 10 to prevent dominance

**Rationale**: Tasks that block others create bottlenecks and should be prioritized to unblock parallel work.

### Strategy Weights

Different strategies emphasize different factors:

| Strategy | Urgency | Importance | Effort | Dependencies |
|----------|---------|------------|--------|--------------|
| **Smart Balance** | 0.3 | 0.3 | 0.2 | 0.2 |
| **Deadline Driven** | 0.7 | 0.2 | 0.05 | 0.05 |
| **High Impact** | 0.1 | 0.7 | 0.1 | 0.1 |
| **Fastest Wins** | 0.2 | 0.2 | 0.5 | 0.1 |

### Edge Case Handling

1. **Overdue Tasks**: Apply exponential penalty to ensure they rise to the top
2. **Missing Data**: Default to neutral values (5.0) rather than failing
3. **Invalid Dates**: Treated as neutral urgency
4. **Circular Dependencies**: Detected using depth-first search (DFS) with recursion stack tracking
5. **Zero/Negative Effort**: Defaults to neutral score to prevent errors

### Circular Dependency Detection

Uses DFS with a recursion stack to detect cycles in the task dependency graph:
def detect_circular_dependencies(tasks):
# Build adjacency list
# Track visited nodes and recursion stack
# DFS traversal marks cycles when revisiting nodes in current path
# Returns list of task IDs involved in cycles


## 🏗️ Design Decisions

### Backend Architecture
- **Django REST Framework**: Provides robust serialization and API structure
- **Stateless API**: Tasks are not persisted by default, allowing flexible client-side management
- **Separated Scoring Logic**: `scoring.py` module can be independently tested and reused
- **Strategy Pattern**: Different scoring strategies implemented as configuration, not separate classes

### Frontend Design
- **Vanilla JavaScript**: No framework dependencies for simplicity and performance
- **Client-side State**: Tasks managed in memory for rapid iteration
- **Progressive Enhancement**: Form validation before API calls reduces server load
- **Responsive Grid**: CSS Grid for flexible layouts on all screen sizes

### Trade-offs Made

1. **No Task Persistence**: Chose not to save tasks to database for simplicity. In production, would add CRUD endpoints and database storage.

2. **Simple Dependency Format**: Used list of IDs rather than foreign keys. Makes bulk JSON input easier but requires client-side management.

3. **Linear Score Combination**: Used weighted sum instead of more complex ML models. Provides transparency and predictability.

4. **Fixed Strategy Weights**: Weights are predefined rather than user-customizable. Could add custom weight UI in future.

5. **No Authentication**: Skipped user auth as specified in requirements. Production system would need user sessions and task ownership.

## ⏱️ Time Breakdown

- **Backend Development**: 2 hours
  - Django setup and models: 20 min
  - Scoring algorithm design: 45 min
  - API endpoints and serializers: 30 min
  - Unit tests: 25 min

- **Frontend Development**: 1.5 hours
  - HTML structure: 20 min
  - CSS styling: 25 min
  - JavaScript logic and API integration: 40 min
  - Testing and bug fixes: 5 min


- **Bonus Features**: 2 hours
  - Date Intelligence: 30 min
  - Eisenhower Matrix: 45 min
  - Testing and refinement: 45 min

**Total Time with Bonuses**: ~6 hours

- **Documentation**: 30 min
  - README writing: 20 min
  - Code comments: 10 min

**Total Time**: ~4 hours

## 🎁 Bonus Features Implemented

### 1. Unit Tests (45 min) ✅
- Comprehensive test suite with 8 tests covering all edge cases
- Tests for urgency, effort, dependencies, circular detection
- 100% pass rate on core algorithm functionality

### 2. Date Intelligence (30 min) ✅
- Weekend-aware urgency calculation
- Business day counting (excludes Saturdays/Sundays)
- More accurate real-world deadline prioritization
- Automatic adjustment for tasks due on weekends

### 3. Eisenhower Matrix View (45 min) ✅
- 2D visualization of tasks by Urgency vs Importance
- Four quadrants: Do First, Schedule, Delegate, Eliminate
- Toggle between list view and matrix view
- Color-coded quadrants with task categorization
- Responsive grid layout for all screen sizes


## 🚀 Future Improvements

Given more time, I would implement:

1. **Task Persistence**: Full CRUD API with database storage
2. **User Authentication**: Multi-user support with task ownership
3. **Custom Weight Configuration**: Allow users to define their own strategy weights
4. **Task History**: Track completed tasks and analyze productivity patterns
5. **Dependency Graph Visualization**: Visual representation of task relationships
6. **Recurring Tasks**: Support for daily/weekly repeating tasks
7. **Tags and Filters**: Category-based organization and filtering

## 📁 Project Structure

task-analyzer/
├── backend/
│ ├── manage.py
│ ├── task_analyzer/ # Django project settings
│ │ ├── settings.py
│ │ ├── urls.py
│ │ └── wsgi.py
│ ├── tasks/ # Main application
│ │ ├── models.py # Task data model
│ │ ├── views.py # API endpoints
│ │ ├── serializers.py # Request/response serialization
│ │ ├── scoring.py # Priority algorithm logic
│ │ ├── urls.py # API routing
│ │ └── tests.py # Unit tests
│ ├── venv/ # Virtual environment
│ └── requirements.txt # Python dependencies
├── frontend/
│ ├── index.html # Main UI
│ ├── styles.css # Styling
│ └── script.js # Client-side logic
└── README.md # This file


## 🔌 API Endpoints

### POST /api/tasks/analyze/
Analyze and sort a list of tasks by priority.

**Request:**
{
"tasks": [
{
"title": "Fix login bug",
"due_date": "2025-11-30",
"estimated_hours": 3,
"importance": 8,
"dependencies": []
}
],
"strategy": "smart_balance"
}


**Response:**
{
"tasks": [...],
"total_tasks": 1,
"strategy_used": "smart_balance",
"circular_dependencies": [],
"has_circular_dependencies": false
}


### POST /api/tasks/suggest/
Get top 3 recommended tasks.

**Request:** Same as analyze endpoint

**Response:**
{
"suggestions": [
{
"rank": 1,
"task": {...},
"recommendation": "Priority #1: OVERDUE | High importance"
}
],
"strategy_used": "smart_balance",
"message": "Top 3 recommended tasks for today"
}
