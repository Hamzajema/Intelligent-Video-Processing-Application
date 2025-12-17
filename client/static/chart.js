// Chart.js configuration and utility functions for the video processing analytics dashboard

// Chart colors configuration
const chartColors = {
    primary: '#667eea',
    secondary: '#764ba2',
    success: '#28a745',
    info: '#17a2b8',
    warning: '#ffc107',
    danger: '#dc3545',
    light: '#f8f9fa',
    dark: '#343a40',
    gradient: ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe']
};

// Initialize all charts when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeCharts();
});

function initializeCharts() {
    // These will be initialized when analytics data is available
    console.log('Charts module loaded and ready');
}

// Performance Metrics Chart
function createPerformanceChart(canvasId, analyticsData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const data = {
        labels: ['Sequential', 'Parallel (2 Workers)', 'Parallel (4 Workers)', 'Parallel (8 Workers)'],
        datasets: [{
            label: 'Processing Time (seconds)',
            data: [
                analyticsData.sequential_time || 120,
                analyticsData.parallel_2_time || 75,
                analyticsData.parallel_4_time || 45,
                analyticsData.parallel_8_time || 35
            ],
            backgroundColor: [
                chartColors.danger,
                chartColors.warning,
                chartColors.info,
                chartColors.success
            ],
            borderColor: [
                chartColors.danger,
                chartColors.warning,
                chartColors.info,
                chartColors.success
            ],
            borderWidth: 2
        }]
    };

    return new Chart(ctx, {
        type: 'bar',
        data: data,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Processing Time Comparison',
                    font: {
                        size: 16
                    }
                },
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Time: ${context.raw}s`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Time (seconds)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Processing Mode'
                    }
                }
            }
        }
    });
}

// Speedup Comparison Chart
function createSpeedupChart(canvasId, analyticsData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const sequentialTime = analyticsData.sequential_time || 120;
    const speedupData = [
        1, // Sequential baseline
        sequentialTime / (analyticsData.parallel_2_time || 75),
        sequentialTime / (analyticsData.parallel_4_time || 45),
        sequentialTime / (analyticsData.parallel_8_time || 35)
    ];

    const data = {
        labels: ['Sequential', '2 Workers', '4 Workers', '8 Workers'],
        datasets: [{
            label: 'Speedup Factor',
            data: speedupData,
            backgroundColor: chartColors.primary,
            borderColor: chartColors.secondary,
            borderWidth: 2,
            fill: false,
            tension: 0.4
        }, {
            label: 'Ideal Speedup',
            data: [1, 2, 4, 8],
            borderColor: chartColors.light,
            borderWidth: 2,
            borderDash: [5, 5],
            fill: false,
            tension: 0,
            pointBackgroundColor: 'transparent',
            pointBorderColor: 'transparent'
        }]
    };

    return new Chart(ctx, {
        type: 'line',
        data: data,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Parallel Speedup Comparison',
                    font: {
                        size: 16
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            if (context.dataset.label === 'Speedup Factor') {
                                return `Speedup: ${context.raw.toFixed(2)}x`;
                            }
                            return `Ideal: ${context.raw}x`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Speedup Factor'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Number of Workers'
                    }
                }
            }
        }
    });
}

// CPU Utilization Chart
function createUtilizationChart(canvasId, analyticsData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const data = {
        labels: ['Sequential', 'Parallel (2 Workers)', 'Parallel (4 Workers)', 'Parallel (8 Workers)'],
        datasets: [{
            label: 'CPU Utilization (%)',
            data: [
                analyticsData.cpu_sequential || 25,
                analyticsData.cpu_parallel_2 || 45,
                analyticsData.cpu_parallel_4 || 75,
                analyticsData.cpu_parallel_8 || 85
            ],
            backgroundColor: [
                'rgba(102, 126, 234, 0.6)',
                'rgba(118, 75, 162, 0.6)',
                'rgba(240, 147, 251, 0.6)',
                'rgba(245, 87, 108, 0.6)'
            ],
            borderColor: [
                chartColors.primary,
                chartColors.secondary,
                '#f093fb',
                '#f5576c'
            ],
            borderWidth: 2
        }]
    };

    return new Chart(ctx, {
        type: 'bar',
        data: data,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'CPU Utilization Comparison',
                    font: {
                        size: 16
                    }
                },
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Utilization: ${context.raw}%`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: {
                        display: true,
                        text: 'CPU Utilization (%)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Processing Mode'
                    }
                }
            }
        }
    });
}

// Frames Per Second Chart
function createFPSChart(canvasId, analyticsData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const data = {
        labels: ['Sequential', 'Parallel (2 Workers)', 'Parallel (4 Workers)', 'Parallel (8 Workers)'],
        datasets: [{
            label: 'Frames Per Second',
            data: [
                analyticsData.fps_sequential || 12,
                analyticsData.fps_parallel_2 || 20,
                analyticsData.fps_parallel_4 || 35,
                analyticsData.fps_parallel_8 || 45
            ],
            backgroundColor: 'rgba(40, 167, 69, 0.6)',
            borderColor: chartColors.success,
            borderWidth: 2,
            fill: false,
            tension: 0.4
        }]
    };

    return new Chart(ctx, {
        type: 'line',
        data: data,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Processing Throughput (FPS)',
                    font: {
                        size: 16
                    }
                },
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Throughput: ${context.raw} FPS`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Frames Per Second'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Processing Mode'
                    }
                }
            }
        }
    });
}

// Operations Distribution Chart
function createOperationsChart(canvasId, operationsData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const operations = operationsData || {
        'Grayscale': 1500,
        'Edge Detection': 1500,
        'Face Detection': 1500,
        'Motion Analysis': 750,
        'Object Detection': 500,
        'Blur': 1000
    };

    const data = {
        labels: Object.keys(operations),
        datasets: [{
            data: Object.values(operations),
            backgroundColor: chartColors.gradient,
            borderColor: chartColors.gradient.map(color => color.replace('0.6', '1')),
            borderWidth: 2
        }]
    };

    return new Chart(ctx, {
        type: 'doughnut',
        data: data,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Operations Distribution',
                    font: {
                        size: 16
                    }
                },
                legend: {
                    position: 'right',
                    labels: {
                        padding: 20
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = Math.round((context.raw / total) * 100);
                            return `${context.label}: ${context.raw} frames (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// Memory Usage Over Time Chart
function createMemoryChart(canvasId, memoryData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const timeLabels = memoryData?.labels || ['0s', '15s', '30s', '45s', '60s', '75s', '90s'];
    const usageData = memoryData?.data || [500, 800, 1200, 1100, 950, 700, 600];

    const data = {
        labels: timeLabels,
        datasets: [{
            label: 'Memory Usage (MB)',
            data: usageData,
            backgroundColor: 'rgba(23, 162, 184, 0.2)',
            borderColor: chartColors.info,
            borderWidth: 3,
            fill: true,
            tension: 0.4
        }]
    };

    return new Chart(ctx, {
        type: 'line',
        data: data,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Memory Usage Over Time',
                    font: {
                        size: 16
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Memory: ${context.raw} MB`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Memory Usage (MB)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Processing Time'
                    }
                }
            }
        }
    });
}

// Processing Timeline Chart
function createTimelineChart(canvasId, timelineData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const phases = timelineData || {
        'Upload': 5,
        'Splitting': 8,
        'Processing': 25,
        'Aggregation': 7,
        'Finalizing': 2
    };

    const data = {
        labels: Object.keys(phases),
        datasets: [{
            data: Object.values(phases),
            backgroundColor: chartColors.gradient,
            borderColor: chartColors.gradient.map(color => color.replace('0.6', '1')),
            borderWidth: 2
        }]
    };

    return new Chart(ctx, {
        type: 'pie',
        data: data,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Processing Phase Timeline',
                    font: {
                        size: 16
                    }
                },
                legend: {
                    position: 'right'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = Math.round((context.raw / total) * 100);
                            return `${context.label}: ${context.raw}s (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// Real-time Processing Progress Chart
function createProgressChart(canvasId, progressData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const data = {
        labels: progressData?.labels || ['Chunk 1', 'Chunk 2', 'Chunk 3', 'Chunk 4', 'Chunk 5', 'Chunk 6'],
        datasets: [{
            label: 'Processing Time per Chunk',
            data: progressData?.data || [12, 8, 15, 10, 9, 11],
            backgroundColor: chartColors.primary,
            borderColor: chartColors.secondary,
            borderWidth: 2
        }]
    };

    return new Chart(ctx, {
        type: 'bar',
        data: data,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Chunk Processing Times',
                    font: {
                        size: 16
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Time: ${context.raw}s`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Time (seconds)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Video Chunks'
                    }
                }
            }
        }
    });
}

// Detection Results Chart
function createDetectionChart(canvasId, detectionData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const data = {
        labels: detectionData?.labels || ['Faces', 'Moving Objects', 'Static Objects', 'Motion Regions'],
        datasets: [{
            label: 'Detection Count',
            data: detectionData?.data || [45, 23, 15, 8],
            backgroundColor: [
                'rgba(102, 126, 234, 0.7)',
                'rgba(118, 75, 162, 0.7)',
                'rgba(240, 147, 251, 0.7)',
                'rgba(245, 87, 108, 0.7)'
            ],
            borderColor: [
                chartColors.primary,
                chartColors.secondary,
                '#f093fb',
                '#f5576c'
            ],
            borderWidth: 2
        }]
    };

    return new Chart(ctx, {
        type: 'bar',
        data: data,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Object Detection Results',
                    font: {
                        size: 16
                    }
                },
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Detections: ${context.raw}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Number of Detections'
                    }
                }
            }
        }
    });
}

// System Metrics Gauge Chart
function createGaugeChart(canvasId, value, maxValue, label) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const data = {
        datasets: [{
            data: [value, maxValue - value],
            backgroundColor: [
                value > maxValue * 0.8 ? chartColors.danger : 
                value > maxValue * 0.6 ? chartColors.warning : chartColors.success,
                '#e9ecef'
            ],
            borderWidth: 0,
            circumference: 180,
            rotation: 270
        }]
    };

    return new Chart(ctx, {
        type: 'doughnut',
        data: data,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: label,
                    font: {
                        size: 14
                    }
                },
                legend: {
                    display: false
                },
                tooltip: {
                    enabled: false
                }
            },
            cutout: '70%'
        }
    });
}

// Multi-metric Dashboard
function createDashboardCharts(analyticsData) {
    const charts = {};
    
    // Performance Comparison
    if (document.getElementById('performanceChart')) {
        charts.performance = createPerformanceChart('performanceChart', analyticsData);
    }
    
    // Speedup Analysis
    if (document.getElementById('speedupChart')) {
        charts.speedup = createSpeedupChart('speedupChart', analyticsData);
    }
    
    // CPU Utilization
    if (document.getElementById('utilizationChart')) {
        charts.utilization = createUtilizationChart('utilizationChart', analyticsData);
    }
    
    // FPS Throughput
    if (document.getElementById('fpsChart')) {
        charts.fps = createFPSChart('fpsChart', analyticsData);
    }
    
    // Operations Distribution
    if (document.getElementById('operationsChart')) {
        charts.operations = createOperationsChart('operationsChart', analyticsData.operations);
    }
    
    // Memory Usage
    if (document.getElementById('memoryChart')) {
        charts.memory = createMemoryChart('memoryChart', analyticsData.memory);
    }
    
    // Processing Timeline
    if (document.getElementById('timelineChart')) {
        charts.timeline = createTimelineChart('timelineChart', analyticsData.timeline);
    }
    
    // Detection Results
    if (document.getElementById('detectionChart')) {
        charts.detection = createDetectionChart('detectionChart', analyticsData.detection);
    }
    
    return charts;
}

// Update charts with real-time data
function updateCharts(charts, newData) {
    if (charts.performance) {
        charts.performance.data.datasets[0].data = [
            newData.sequential_time || 120,
            newData.parallel_2_time || 75,
            newData.parallel_4_time || 45,
            newData.parallel_8_time || 35
        ];
        charts.performance.update();
    }
    
    if (charts.speedup) {
        const sequentialTime = newData.sequential_time || 120;
        charts.speedup.data.datasets[0].data = [
            1,
            sequentialTime / (newData.parallel_2_time || 75),
            sequentialTime / (newData.parallel_4_time || 45),
            sequentialTime / (newData.parallel_8_time || 35)
        ];
        charts.speedup.update();
    }
    
    // Update other charts similarly...
}

// Export functions for use in other scripts
window.VideoCharts = {
    createPerformanceChart,
    createSpeedupChart,
    createUtilizationChart,
    createFPSChart,
    createOperationsChart,
    createMemoryChart,
    createTimelineChart,
    createProgressChart,
    createDetectionChart,
    createGaugeChart,
    createDashboardCharts,
    updateCharts,
    chartColors
};

// Utility function to create canvas elements dynamically
function createChartCanvas(id, width = 400, height = 300) {
    const canvas = document.createElement('canvas');
    canvas.id = id;
    canvas.width = width;
    canvas.height = height;
    canvas.style.maxWidth = '100%';
    return canvas;
}

function createRealCharts(analyticsData) {
    try {
        if (window.VideoCharts && window.VideoCharts.createDashboardCharts) {
            currentCharts = window.VideoCharts.createDashboardCharts(analyticsData);
        } else {
            // Fallback: Create basic motion chart
            createMotionIntensityChart(analyticsData);
        }
    } catch (error) {
        console.error('Error creating charts:', error);
        createMotionIntensityChart(analyticsData);
    }
}

function createMotionIntensityChart(analyticsData) {
    const frameAnalytics = analyticsData.frame_level_analytics || [];
    const operations = analyticsData.operations_performed || [];
    
    if (!operations.includes('motion_analysis') || frameAnalytics.length === 0) {
        return;
    }
    
    // Extract motion intensity data
    const motionData = [];
    const labels = [];
    
    for (let i = 0; i < Math.min(frameAnalytics.length, 50); i++) { // Show first 50 frames for performance
        const frame = frameAnalytics[i];
        if (frame.analytics.motion_analysis) {
            motionData.push(frame.analytics.motion_analysis.motion_intensity || 0);
            labels.push(`Frame ${i + 1}`);
        }
    }
    
    if (motionData.length > 0) {
        const ctx = document.getElementById('detectionChart').getContext('2d');
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Motion Intensity',
                    data: motionData,
                    borderColor: '#28a745',
                    backgroundColor: 'rgba(40, 167, 69, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Motion Intensity Over Time'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Motion Intensity'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Frame Number'
                        }
                    }
                }
            }
        });
    }
}


// Auto-initialize charts when analytics data is available
window.initVideoAnalyticsCharts = function(analyticsData) {
    return createDashboardCharts(analyticsData);
};