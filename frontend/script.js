// API Configuration
const API_BASE_URL = 'http://127.0.0.1:8000/api/tasks';

// State Management
let tasks = [];
let taskIdCounter = 1;

// DOM Elements
const taskForm = document.getElementById('taskForm');
const bulkJsonInput = document.getElementById('bulkJson');
const loadBulkBtn = document.getElementById('loadBulk');
const analyzeBtn = document.getElementById('analyzeBtn');
const suggestBtn = document.getElementById('suggestBtn');
const clearBtn = document.getElementById('clearBtn');
const taskList = document.getElementById('taskList');
const taskCount = document.getElementById('taskCount');
const strategySelect = document.getElementById('strategy');
const outputSection = document.getElementById('outputSection');
const resultsContainer = document.getElementById('resultsContainer');
const loadingSpinner = document.getElementById('loadingSpinner');
const errorMessage = document.getElementById('errorMessage');
const importanceSlider = document.getElementById('importance');
const importanceValue = document.getElementById('importanceValue');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    updateTaskList();
    setupEventListeners();
});

// Event Listeners
function setupEventListeners() {
    taskForm.addEventListener('submit', handleAddTask);
    loadBulkBtn.addEventListener('click', handleLoadBulk);
    analyzeBtn.addEventListener('click', handleAnalyze);
    suggestBtn.addEventListener('click', handleSuggest);
    clearBtn.addEventListener('click', handleClear);
    importanceSlider.addEventListener('input', (e) => {
        importanceValue.textContent = e.target.value;
    });
}

// Add Single Task
function handleAddTask(e) {
    e.preventDefault();
    
    const title = document.getElementById('title').value.trim();
    const dueDate = document.getElementById('dueDate').value;
    const estimatedHours = parseFloat(document.getElementById('estimatedHours').value);
    const importance = parseInt(document.getElementById('importance').value);
    const dependenciesInput = document.getElementById('dependencies').value.trim();
    
    // Validation
    if (!title || !dueDate || !estimatedHours) {
        showError('Please fill in all required fields');
        return;
    }
    
    if (estimatedHours <= 0) {
        showError('Estimated hours must be greater than 0');
        return;
    }
    
    if (importance < 1 || importance > 10) {
        showError('Importance must be between 1 and 10');
        return;
    }
    
    // Parse dependencies
    const dependencies = dependenciesInput
        ? dependenciesInput.split(',').map(d => d.trim()).filter(d => d)
        : [];
    
    // Create task
    const task = {
        id: `task${taskIdCounter++}`,
        title,
        due_date: dueDate,
        estimated_hours: estimatedHours,
        importance,
        dependencies
    };
    
    tasks.push(task);
    updateTaskList();
    taskForm.reset();
    importanceValue.textContent = '5';
    hideError();
}

// Load Bulk JSON
function handleLoadBulk() {
    const jsonInput = bulkJsonInput.value.trim();
    
    if (!jsonInput) {
        showError('Please enter JSON data');
        return;
    }
    
    try {
        const parsedTasks = JSON.parse(jsonInput);
        
        if (!Array.isArray(parsedTasks)) {
            showError('JSON must be an array of tasks');
            return;
        }
        
        // Validate and add IDs
        parsedTasks.forEach((task, index) => {
            if (!task.id) {
                task.id = `task${taskIdCounter++}`;
            }
            if (!task.dependencies) {
                task.dependencies = [];
            }
        });
        
        tasks = [...tasks, ...parsedTasks];
        updateTaskList();
        bulkJsonInput.value = '';
        hideError();
        
    } catch (error) {
        showError('Invalid JSON format: ' + error.message);
    }
}

// Update Task List Display
function updateTaskList() {
    taskCount.textContent = tasks.length;
    
    if (tasks.length === 0) {
        taskList.innerHTML = '<p style="color: #999; text-align: center;">No tasks added yet</p>';
        analyzeBtn.disabled = true;
        suggestBtn.disabled = true;
        return;
    }
    
    analyzeBtn.disabled = false;
    suggestBtn.disabled = false;
    
    taskList.innerHTML = tasks.map((task, index) => `
        <div class="task-item-simple">
            <div>
                <strong>${task.title}</strong> - 
                Due: ${task.due_date}, 
                Effort: ${task.estimated_hours}h, 
                Importance: ${task.importance}/10
            </div>
            <button onclick="removeTask(${index})">Remove</button>
        </div>
    `).join('');
}

// Remove Task
function removeTask(index) {
    tasks.splice(index, 1);
    updateTaskList();
}

// Clear All Tasks
function handleClear() {
    if (tasks.length === 0) return;
    
    if (confirm('Are you sure you want to clear all tasks?')) {
        tasks = [];
        updateTaskList();
        outputSection.style.display = 'none';
        hideError();
    }
}

// Analyze Tasks
async function handleAnalyze() {
    if (tasks.length === 0) {
        showError('Please add at least one task');
        return;
    }
    
    const strategy = strategySelect.value;
    
    showLoading();
    hideError();
    
    try {
        const response = await fetch(`${API_BASE_URL}/analyze/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                tasks: tasks,
                strategy: strategy
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.message || 'Analysis failed');
        }
        
        const data = await response.json();
        displayResults(data, false);
        
    } catch (error) {
        showError('Error analyzing tasks: ' + error.message);
    } finally {
        hideLoading();
    }
}

// Get Top 3 Suggestions
async function handleSuggest() {
    if (tasks.length === 0) {
        showError('Please add at least one task');
        return;
    }
    
    const strategy = strategySelect.value;
    
    showLoading();
    hideError();
    
    try {
        const response = await fetch(`${API_BASE_URL}/suggest/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                tasks: tasks,
                strategy: strategy
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.message || 'Suggestion failed');
        }
        
        const data = await response.json();
        displaySuggestions(data);
        
    } catch (error) {
        showError('Error getting suggestions: ' + error.message);
    } finally {
        hideLoading();
    }
}

// Display Results
function displayResults(data, isSuggestion = false) {
    outputSection.style.display = 'block';
    
    // Update stats
    document.getElementById('totalTasks').textContent = data.total_tasks || data.tasks.length;
    document.getElementById('strategyUsed').textContent = formatStrategy(data.strategy_used);
    
    // Show circular dependency warning
    const circularWarning = document.getElementById('circularWarning');
    if (data.has_circular_dependencies) {
        circularWarning.style.display = 'block';
    } else {
        circularWarning.style.display = 'none';
    }
    
    // Display tasks
    const tasksToDisplay = data.tasks || [];
    resultsContainer.innerHTML = tasksToDisplay.map(task => createTaskCard(task)).join('');
    
    // Scroll to results
    outputSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

        // Add Show Matrix button handler
    const showMatrixBtn = document.getElementById('showMatrixBtn');
    if (showMatrixBtn) {
        showMatrixBtn.onclick = () => showEisenhowerMatrix(data);
    }

}

// Display Suggestions
function displaySuggestions(data) {
    outputSection.style.display = 'block';
    
    document.getElementById('totalTasks').textContent = data.suggestions.length;
    document.getElementById('strategyUsed').textContent = formatStrategy(data.strategy_used);
    document.getElementById('circularWarning').style.display = 'none';
    
    resultsContainer.innerHTML = `
        <div style="background: #edf2f7; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
            <h3 style="color: #333; margin-bottom: 10px;">📋 ${data.message}</h3>
        </div>
        ${data.suggestions.map(suggestion => createSuggestionCard(suggestion)).join('')}
    `;
    
    outputSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Create Task Card
function createTaskCard(task) {
    const priorityLevel = getPriorityLevel(task.priority_score);
    
    return `
        <div class="task-card">
            <div class="task-header">
                <div class="task-title">${task.title}</div>
                <div class="priority-badge priority-${priorityLevel.toLowerCase()}">
                    ${priorityLevel} Priority (${task.priority_score})
                </div>
            </div>
            
            <div class="task-details">
                <div class="detail-item">
                    <span class="detail-label">Due Date</span>
                    <span class="detail-value">${task.due_date}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">Effort</span>
                    <span class="detail-value">${task.estimated_hours}h</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">Importance</span>
                    <span class="detail-value">${task.importance}/10</span>
                </div>
            </div>
            
            <div class="task-explanation">
                💡 ${task.explanation}
            </div>
            
            <div class="score-breakdown">
                <div class="score-item">
                    <span class="score-label">Urgency</span>
                    <span class="score-value">${task.score_breakdown.urgency}</span>
                </div>
                <div class="score-item">
                    <span class="score-label">Importance</span>
                    <span class="score-value">${task.score_breakdown.importance}</span>
                </div>
                <div class="score-item">
                    <span class="score-label">Effort</span>
                    <span class="score-value">${task.score_breakdown.effort}</span>
                </div>
                <div class="score-item">
                    <span class="score-label">Dependencies</span>
                    <span class="score-value">${task.score_breakdown.dependencies}</span>
                </div>
            </div>
        </div>
    `;
}

// Create Suggestion Card
function createSuggestionCard(suggestion) {
    return `
        <div class="task-card" style="border-left: 5px solid #9f7aea;">
            <div style="background: #e9d8fd; padding: 10px; border-radius: 6px; margin-bottom: 15px;">
                <strong>Rank #${suggestion.rank}:</strong> ${suggestion.recommendation}
            </div>
            ${createTaskCard(suggestion.task).replace('<div class="task-card">', '').replace('</div>', '')}
        </div>
    `;
}

// Helper Functions
function getPriorityLevel(score) {
    if (score >= 8) return 'High';
    if (score >= 5) return 'Medium';
    return 'Low';
}

function formatStrategy(strategy) {
    const strategies = {
        'smart_balance': 'Smart Balance',
        'deadline_driven': 'Deadline Driven',
        'high_impact': 'High Impact',
        'fastest_wins': 'Fastest Wins'
    };
    return strategies[strategy] || strategy;
}

function showLoading() {
    loadingSpinner.style.display = 'block';
    analyzeBtn.disabled = true;
    suggestBtn.disabled = true;
}

function hideLoading() {
    loadingSpinner.style.display = 'none';
    analyzeBtn.disabled = false;
    suggestBtn.disabled = false;
}

function showError(message) {
    errorMessage.textContent = '❌ ' + message;
    errorMessage.style.display = 'block';
    setTimeout(hideError, 5000);
}

function hideError() {
    errorMessage.style.display = 'none';
}


// Eisenhower Matrix Functions
function showEisenhowerMatrix(data) {
    const matrixContainer = document.getElementById('matrixContainer');
    const resultsContainer = document.getElementById('resultsContainer');
    const showMatrixBtn = document.getElementById('showMatrixBtn');
    const toggleViewBtn = document.getElementById('toggleView');
    
    // Categorize tasks into quadrants
    const quadrants = categorizeTasksForMatrix(data.tasks);
    
    // Populate each quadrant
    document.getElementById('quadrant-urgent-important').innerHTML = 
        renderMatrixTasks(quadrants.urgentImportant, 'Urgent & Important');
    document.getElementById('quadrant-not-urgent-important').innerHTML = 
        renderMatrixTasks(quadrants.notUrgentImportant, 'Important but Not Urgent');
    document.getElementById('quadrant-urgent-not-important').innerHTML = 
        renderMatrixTasks(quadrants.urgentNotImportant, 'Urgent but Not Important');
    document.getElementById('quadrant-not-urgent-not-important').innerHTML = 
        renderMatrixTasks(quadrants.notUrgentNotImportant, 'Neither Urgent nor Important');
    
    // Show matrix, hide list
    matrixContainer.style.display = 'block';
    resultsContainer.style.display = 'none';
    if (showMatrixBtn) showMatrixBtn.style.display = 'none';
    
    // Setup toggle button
    if (toggleViewBtn) {
        toggleViewBtn.onclick = () => {
            matrixContainer.style.display = 'none';
            resultsContainer.style.display = 'block';
            if (showMatrixBtn) showMatrixBtn.style.display = 'inline-block';
        };
    }
}

function categorizeTasksForMatrix(tasks) {
    const quadrants = {
        urgentImportant: [],
        notUrgentImportant: [],
        urgentNotImportant: [],
        notUrgentNotImportant: []
    };
    
    tasks.forEach(task => {
        const urgencyScore = task.score_breakdown.urgency;
        const importanceScore = task.score_breakdown.importance;
        
        // Define thresholds
        const isUrgent = urgencyScore >= 7;
        const isImportant = importanceScore >= 7;
        
        if (isUrgent && isImportant) {
            quadrants.urgentImportant.push(task);
        } else if (!isUrgent && isImportant) {
            quadrants.notUrgentImportant.push(task);
        } else if (isUrgent && !isImportant) {
            quadrants.urgentNotImportant.push(task);
        } else {
            quadrants.notUrgentNotImportant.push(task);
        }
    });
    
    return quadrants;
}

function renderMatrixTasks(tasks, quadrantName) {
    if (tasks.length === 0) {
        return `<p style="text-align: center; color: #999; padding: 20px;">No tasks in this quadrant</p>`;
    }
    
    return tasks.map(task => `
        <div class="matrix-task-item">
            <div class="matrix-task-title">${task.title}</div>
            <div class="matrix-task-meta">
                <span>📅 ${task.due_date}</span>
                <span>⏱️ ${task.estimated_hours}h</span>
            </div>
            <div class="matrix-task-meta">
                <span>Urgency: ${task.score_breakdown.urgency}</span>
                <span>Importance: ${task.score_breakdown.importance}</span>
            </div>
            <div class="matrix-task-score">Priority Score: ${task.priority_score}</div>
        </div>
    `).join('');
}
