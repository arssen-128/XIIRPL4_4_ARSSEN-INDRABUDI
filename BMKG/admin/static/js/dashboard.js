// Dashboard JavaScript Functions

// Sidebar Navigation
function showSection(sectionId) {
    // Remove active class from all nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    
    // Add active class to clicked link
    event.target.closest('.nav-link').classList.add('active');
    
    // Update page title
    const titles = {
        'dashboard': 'Dashboard Overview',
        'top-questions': 'Top Questions Analysis',
        'intent-analysis': 'Intent Analysis',
        'location-popularity': 'Location Popularity',
        'time-trends': 'Time Trends',
        'unanswered': 'Unanswered Questions',
        'logs': 'System Logs',
        'settings': 'System Settings'
    };
    
    document.querySelector('.top-navbar h4').textContent = titles[sectionId] || 'Dashboard';
    
    // Scroll to top
    window.scrollTo(0, 0);
}

// Refresh Data Function
function refreshData() {
    fetch('/api/refresh')
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                location.reload();
            }
        })
        .catch(error => {
            console.error('Error refreshing data:', error);
            alert('Error refreshing data');
        });
}

// Mobile sidebar toggle
function toggleSidebar() {
    document.querySelector('.sidebar').classList.toggle('show');
}

// Close sidebar on mobile when clicking outside
document.addEventListener('click', function(event) {
    const sidebar = document.querySelector('.sidebar');
    const toggleBtn = document.querySelector('.sidebar-toggle');
    
    if (window.innerWidth <= 768 && 
        !sidebar.contains(event.target) && 
        !toggleBtn.contains(event.target)) {
        sidebar.classList.remove('show');
    }
});

// Auto refresh every 5 minutes
setInterval(refreshData, 300000);

// Initialize Charts
function initializeCharts() {
    // Intent Chart
    if (window.intentData) {
        const intentCtx = document.getElementById('intentChart');
        if (intentCtx) {
            const intentLabels = Object.keys(window.intentData);
            const intentValues = Object.values(window.intentData).map(item => item[0]);
            
            new Chart(intentCtx.getContext('2d'), {
                type: 'doughnut',
                data: {
                    labels: intentLabels,
                    datasets: [{
                        data: intentValues,
                        backgroundColor: ['#667eea', '#28a745', '#6c757d'],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });
        }
    }

    // Location Chart
    if (window.locationData) {
        const locationCtx = document.getElementById('locationChart');
        if (locationCtx) {
            const locationLabels = window.locationData.map(item => item[0]);
            const locationValues = window.locationData.map(item => item[1]);
            
            new Chart(locationCtx.getContext('2d'), {
                type: 'bar',
                data: {
                    labels: locationLabels,
                    datasets: [{
                        label: 'Frekuensi',
                        data: locationValues,
                        backgroundColor: '#667eea',
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        }
    }

    // Time Chart
    if (window.timeData) {
        const timeCtx = document.getElementById('timeChart');
        if (timeCtx) {
            const hours = Object.keys(window.timeData).map(h => h + ':00');
            const hourValues = Object.values(window.timeData);
            
            new Chart(timeCtx.getContext('2d'), {
                type: 'line',
                data: {
                    labels: hours,
                    datasets: [{
                        label: 'Pertanyaan per Jam',
                        data: hourValues,
                        borderColor: '#667eea',
                        backgroundColor: 'rgba(102, 126, 234, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        }
    }
}

// Load Data via AJAX
async function loadChartData() {
    try {
        const response = await fetch('/api/data');
        const data = await response.json();
        
        if (data.error) {
            console.error('Error loading data:', data.error);
            return;
        }
        
        window.intentData = data.intent_analysis;
        window.locationData = data.location_analysis;
        window.timeData = data.time_analysis.by_hour;
        
        initializeCharts();
    } catch (error) {
        console.error('Error loading data:', error);
    }
}


// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    loadChartData();
});
