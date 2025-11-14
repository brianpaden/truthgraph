/**
 * TruthGraph Health Monitoring Dashboard
 * Real-time metrics visualization with Chart.js
 */

// Configuration
const CONFIG = {
    apiBaseUrl: window.location.protocol + '//' + window.location.hostname + ':8000',
    refreshInterval: 10000, // 10 seconds
    chartMaxDataPoints: 60, // 1 hour at 1 minute intervals
};

// Chart instances storage
const charts = {};

// Initialize dashboard
document.addEventListener('DOMContentLoaded', () => {
    console.log('Dashboard initializing...');
    initializeTabs();
    initializeCharts();
    fetchAllMetrics();
    startAutoRefresh();
});

/**
 * Tab Navigation
 */
function initializeTabs() {
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabContents = document.querySelectorAll('.tab-content');

    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const targetTab = button.dataset.tab;

            // Update button states
            tabButtons.forEach(btn => btn.classList.remove('active'));
            button.classList.add('active');

            // Update content visibility
            tabContents.forEach(content => {
                content.classList.remove('active');
                if (content.id === `tab-${targetTab}`) {
                    content.classList.add('active');
                }
            });
        });
    });
}

/**
 * Initialize all Chart.js charts
 */
function initializeCharts() {
    // Default chart configuration
    const defaultOptions = {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                display: true,
                position: 'top',
            },
        },
        scales: {
            y: {
                beginAtZero: true,
            },
        },
    };

    // CPU Gauge (doughnut chart)
    const cpuGaugeCtx = document.getElementById('cpuGauge');
    if (cpuGaugeCtx) {
        charts.cpuGauge = new Chart(cpuGaugeCtx, {
            type: 'doughnut',
            data: {
                datasets: [{
                    data: [0, 100],
                    backgroundColor: ['#2563eb', '#e5e7eb'],
                    borderWidth: 0,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                circumference: 180,
                rotation: 270,
                cutout: '70%',
                plugins: {
                    legend: { display: false },
                    tooltip: { enabled: false },
                },
            },
        });
    }

    // Memory Gauge
    const memoryGaugeCtx = document.getElementById('memoryGauge');
    if (memoryGaugeCtx) {
        charts.memoryGauge = new Chart(memoryGaugeCtx, {
            type: 'doughnut',
            data: {
                datasets: [{
                    data: [0, 100],
                    backgroundColor: ['#10b981', '#e5e7eb'],
                    borderWidth: 0,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                circumference: 180,
                rotation: 270,
                cutout: '70%',
                plugins: {
                    legend: { display: false },
                    tooltip: { enabled: false },
                },
            },
        });
    }

    // API Request Chart (line)
    const apiRequestCtx = document.getElementById('apiRequestChart');
    if (apiRequestCtx) {
        charts.apiRequest = new Chart(apiRequestCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Total Requests',
                    data: [],
                    borderColor: '#2563eb',
                    backgroundColor: 'rgba(37, 99, 235, 0.1)',
                    tension: 0.4,
                    fill: true,
                }]
            },
            options: defaultOptions,
        });
    }

    // API Response Time Chart
    const apiResponseCtx = document.getElementById('apiResponseChart');
    if (apiResponseCtx) {
        charts.apiResponse = new Chart(apiResponseCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Response Time (ms)',
                    data: [],
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    tension: 0.4,
                    fill: true,
                }]
            },
            options: defaultOptions,
        });
    }

    // Container CPU Chart
    const containerCpuCtx = document.getElementById('containerCpuChart');
    if (containerCpuCtx) {
        charts.containerCpu = new Chart(containerCpuCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'CPU %',
                    data: [],
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    tension: 0.4,
                    fill: true,
                }]
            },
            options: defaultOptions,
        });
    }

    // Container Memory Chart
    const containerMemoryCtx = document.getElementById('containerMemoryChart');
    if (containerMemoryCtx) {
        charts.containerMemory = new Chart(containerMemoryCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Memory (MB)',
                    data: [],
                    borderColor: '#ef4444',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    tension: 0.4,
                    fill: true,
                }]
            },
            options: defaultOptions,
        });
    }

    // Workers Active Chart
    const workersActiveCtx = document.getElementById('workersActiveChart');
    if (workersActiveCtx) {
        charts.workersActive = new Chart(workersActiveCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [
                    {
                        label: 'Active Workers',
                        data: [],
                        borderColor: '#2563eb',
                        backgroundColor: 'rgba(37, 99, 235, 0.1)',
                        tension: 0.4,
                        fill: true,
                    },
                    {
                        label: 'Total Workers',
                        data: [],
                        borderColor: '#6b7280',
                        backgroundColor: 'rgba(107, 114, 128, 0.1)',
                        tension: 0.4,
                        fill: false,
                    }
                ]
            },
            options: defaultOptions,
        });
    }

    // Queue Depth Chart
    const queueDepthCtx = document.getElementById('queueDepthChart');
    if (queueDepthCtx) {
        charts.queueDepth = new Chart(queueDepthCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Queue Depth',
                    data: [],
                    borderColor: '#8b5cf6',
                    backgroundColor: 'rgba(139, 92, 246, 0.1)',
                    tension: 0.4,
                    fill: true,
                }]
            },
            options: defaultOptions,
        });
    }

    // Database Connection Chart
    const dbConnectionCtx = document.getElementById('dbConnectionChart');
    if (dbConnectionCtx) {
        charts.dbConnection = new Chart(dbConnectionCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [
                    {
                        label: 'Active',
                        data: [],
                        borderColor: '#2563eb',
                        backgroundColor: 'rgba(37, 99, 235, 0.1)',
                        tension: 0.4,
                        fill: true,
                    },
                    {
                        label: 'Idle',
                        data: [],
                        borderColor: '#10b981',
                        backgroundColor: 'rgba(16, 185, 129, 0.1)',
                        tension: 0.4,
                        fill: true,
                    }
                ]
            },
            options: defaultOptions,
        });
    }

    // Database Latency Chart
    const dbLatencyCtx = document.getElementById('dbLatencyChart');
    if (dbLatencyCtx) {
        charts.dbLatency = new Chart(dbLatencyCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Query Latency (ms)',
                    data: [],
                    borderColor: '#ef4444',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    tension: 0.4,
                    fill: true,
                }]
            },
            options: defaultOptions,
        });
    }

    // ML Embedding Chart
    const mlEmbeddingCtx = document.getElementById('mlEmbeddingChart');
    if (mlEmbeddingCtx) {
        charts.mlEmbedding = new Chart(mlEmbeddingCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Latency (ms)',
                    data: [],
                    borderColor: '#8b5cf6',
                    backgroundColor: 'rgba(139, 92, 246, 0.1)',
                    tension: 0.4,
                    fill: true,
                }]
            },
            options: defaultOptions,
        });
    }

    // ML NLI Chart
    const mlNLICtx = document.getElementById('mlNLIChart');
    if (mlNLICtx) {
        charts.mlNLI = new Chart(mlNLICtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Latency (ms)',
                    data: [],
                    borderColor: '#ec4899',
                    backgroundColor: 'rgba(236, 72, 153, 0.1)',
                    tension: 0.4,
                    fill: true,
                }]
            },
            options: defaultOptions,
        });
    }
}

/**
 * Fetch all metrics from API
 */
async function fetchAllMetrics() {
    try {
        await Promise.all([
            fetchOverviewMetrics(),
            fetchAPIMetrics(),
            fetchContainerMetrics(),
            fetchWorkerMetrics(),
            fetchDatabaseMetrics(),
            fetchMLMetrics(),
        ]);

        updateLastUpdateTime();
    } catch (error) {
        console.error('Error fetching metrics:', error);
    }
}

/**
 * Fetch overview/health metrics
 */
async function fetchOverviewMetrics() {
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}/api/v1/health/detailed`);
        const data = await response.json();

        // Update overall health
        updateElement('overallHealth', data.status);
        updateStatusIndicator('overallStatus', data.status);

        // Update uptime
        const uptimeFormatted = formatUptime(data.uptime_seconds);
        updateElement('uptime', uptimeFormatted);

        // Update service health
        updateServiceHealth(data.services);

        // Fetch process metrics for CPU/Memory
        const metricsResponse = await fetch(`${CONFIG.apiBaseUrl}/api/v1/metrics/overview`);
        const metricsData = await metricsResponse.json();

        if (metricsData.metrics) {
            const cpuPercent = metricsData.metrics['app.process.cpu.percent']?.value || 0;
            const memoryMB = metricsData.metrics['app.process.memory.rss_mb']?.value || 0;

            updateElement('cpuUsage', `${cpuPercent.toFixed(1)}%`);
            updateElement('memoryUsage', `${memoryMB.toFixed(0)} MB`);

            // Update gauges
            updateGauge(charts.cpuGauge, cpuPercent);
            updateGauge(charts.memoryGauge, Math.min(100, (memoryMB / 1024) * 100)); // Assume 1GB max
        }
    } catch (error) {
        console.error('Error fetching overview metrics:', error);
    }
}

/**
 * Fetch API metrics
 */
async function fetchAPIMetrics() {
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}/api/v1/metrics/api`);
        const data = await response.json();

        if (data.current) {
            updateElement('apiRequestsTotal', formatNumber(data.current['api.requests.total']?.value || 0));
            updateElement('apiResponseTime', `${(data.current['api.response.time_ms']?.value || 0).toFixed(2)} ms`);
            updateElement('apiActiveRequests', formatNumber(data.current['api.requests.in_progress']?.value || 0));
        }

        if (data.derived) {
            updateElement('apiErrorRate', `${data.derived.error_rate_percent}%`);
        }

        // Update charts
        if (data.timeseries && data.timeseries['api.requests.total']) {
            updateLineChart(charts.apiRequest, data.timeseries['api.requests.total']);
        }

        if (data.timeseries && data.timeseries['api.response.time_ms']) {
            updateLineChart(charts.apiResponse, data.timeseries['api.response.time_ms']);
        }
    } catch (error) {
        console.error('Error fetching API metrics:', error);
    }
}

/**
 * Fetch container metrics
 */
async function fetchContainerMetrics() {
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}/api/v1/metrics/containers`);
        const data = await response.json();

        if (data.current) {
            const cpuPercent = data.current['container.cpu.percent']?.value || 0;
            const memoryMB = data.current['container.memory.usage_mb']?.value || 0;
            const memoryLimit = data.current['container.memory.limit_mb']?.value || 0;
            const netRx = data.current['container.network.rx_bytes']?.value || 0;
            const netTx = data.current['container.network.tx_bytes']?.value || 0;

            updateElement('containerCpu', `${cpuPercent.toFixed(1)}%`);
            updateElement('containerMemory', `${memoryMB.toFixed(0)} / ${memoryLimit.toFixed(0)} MB`);
            updateElement('containerNetRx', formatBytes(netRx));
            updateElement('containerNetTx', formatBytes(netTx));
        }

        // Update charts
        if (data.timeseries && data.timeseries['container.cpu.percent']) {
            updateLineChart(charts.containerCpu, data.timeseries['container.cpu.percent']);
        }

        if (data.timeseries && data.timeseries['container.memory.usage_mb']) {
            updateLineChart(charts.containerMemory, data.timeseries['container.memory.usage_mb']);
        }
    } catch (error) {
        console.error('Error fetching container metrics:', error);
    }
}

/**
 * Fetch worker pool metrics
 */
async function fetchWorkerMetrics() {
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}/api/v1/metrics/workers`);
        const data = await response.json();

        if (data.current) {
            updateElement('workersActive', formatNumber(data.current['workers.active']?.value || 0));
            updateElement('queueDepth', formatNumber(data.current['queue.depth']?.value || 0));
            updateElement('tasksCompleted', formatNumber(data.current['task.completed']?.value || 0));
        }

        if (data.derived) {
            updateElement('taskSuccessRate', `${data.derived.success_rate_percent}%`);
        }

        // Update charts
        if (data.timeseries) {
            if (data.timeseries['workers.active']) {
                const activeData = data.timeseries['workers.active'];
                const totalData = data.timeseries['workers.total'] || [];
                updateMultiLineChart(charts.workersActive, [activeData, totalData]);
            }

            if (data.timeseries['queue.depth']) {
                updateLineChart(charts.queueDepth, data.timeseries['queue.depth']);
            }
        }
    } catch (error) {
        console.error('Error fetching worker metrics:', error);
    }
}

/**
 * Fetch database metrics
 */
async function fetchDatabaseMetrics() {
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}/api/v1/metrics/database`);
        const data = await response.json();

        if (data.current) {
            updateElement('dbPoolSize', formatNumber(data.current['db.connection.pool.size']?.value || 0));
            updateElement('dbActiveConns', formatNumber(data.current['db.connection.pool.active']?.value || 0));
            updateElement('dbIdleConns', formatNumber(data.current['db.connection.pool.idle']?.value || 0));
            updateElement('dbQueryLatency', `${(data.current['db.query.duration_ms']?.value || 0).toFixed(2)} ms`);
        }

        // Update charts
        if (data.timeseries) {
            if (data.timeseries['db.connection.pool.active']) {
                const activeData = data.timeseries['db.connection.pool.active'];
                const idleData = data.timeseries['db.connection.pool.idle'] || [];
                updateMultiLineChart(charts.dbConnection, [activeData, idleData]);
            }

            if (data.timeseries['db.query.duration_ms']) {
                updateLineChart(charts.dbLatency, data.timeseries['db.query.duration_ms']);
            }
        }
    } catch (error) {
        console.error('Error fetching database metrics:', error);
    }
}

/**
 * Fetch ML pipeline metrics
 */
async function fetchMLMetrics() {
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}/api/v1/metrics/ml`);
        const data = await response.json();

        if (data.current) {
            updateElement('mlEmbeddingLatency', `${(data.current['ml.embedding.latency_ms']?.value || 0).toFixed(2)} ms`);
            updateElement('mlNLILatency', `${(data.current['ml.nli.latency_ms']?.value || 0).toFixed(2)} ms`);
        }

        if (data.derived) {
            updateElement('mlEmbeddingCacheRate', `${data.derived.embedding_cache_hit_rate_percent}%`);
            updateElement('mlNLICacheRate', `${data.derived.nli_cache_hit_rate_percent}%`);
        }

        // Update charts
        if (data.timeseries) {
            if (data.timeseries['ml.embedding.latency_ms']) {
                updateLineChart(charts.mlEmbedding, data.timeseries['ml.embedding.latency_ms']);
            }

            if (data.timeseries['ml.nli.latency_ms']) {
                updateLineChart(charts.mlNLI, data.timeseries['ml.nli.latency_ms']);
            }
        }
    } catch (error) {
        console.error('Error fetching ML metrics:', error);
    }
}

/**
 * Update service health status
 */
function updateServiceHealth(services) {
    const serviceMap = {
        database: 'serviceDatabase',
        workers: 'serviceWorkers',
        embedding_service: 'serviceEmbedding',
        nli_service: 'serviceNLI',
    };

    for (const [serviceName, elementId] of Object.entries(serviceMap)) {
        const service = services[serviceName];
        if (service) {
            const card = document.getElementById(elementId);
            const indicator = card.querySelector('.status-indicator');
            const message = card.querySelector('.status-message');

            card.className = `service-card ${service.status}`;
            indicator.className = `status-indicator ${service.status}`;
            indicator.textContent = service.status;
            message.textContent = service.message;
        }
    }
}

/**
 * Update gauge chart
 */
function updateGauge(chart, value) {
    if (!chart) return;
    const remaining = Math.max(0, 100 - value);
    chart.data.datasets[0].data = [value, remaining];
    chart.update('none');
}

/**
 * Update line chart with time series data
 */
function updateLineChart(chart, timeseriesData) {
    if (!chart || !timeseriesData || timeseriesData.length === 0) return;

    const labels = timeseriesData.map(d => formatTime(d.timestamp));
    const values = timeseriesData.map(d => d.value);

    chart.data.labels = labels;
    chart.data.datasets[0].data = values;
    chart.update('none');
}

/**
 * Update multi-line chart
 */
function updateMultiLineChart(chart, datasetsArray) {
    if (!chart || !datasetsArray || datasetsArray.length === 0) return;

    const labels = datasetsArray[0].map(d => formatTime(d.timestamp));

    chart.data.labels = labels;
    datasetsArray.forEach((dataset, index) => {
        if (chart.data.datasets[index]) {
            chart.data.datasets[index].data = dataset.map(d => d.value);
        }
    });

    chart.update('none');
}

/**
 * Update DOM element text content
 */
function updateElement(id, value) {
    const element = document.getElementById(id);
    if (element) {
        element.textContent = value;
    }
}

/**
 * Update status indicator
 */
function updateStatusIndicator(id, status) {
    const element = document.getElementById(id);
    if (element) {
        element.className = `status-indicator ${status}`;
        element.textContent = status;
    }
}

/**
 * Update last update timestamp
 */
function updateLastUpdateTime() {
    const now = new Date();
    const formatted = now.toLocaleTimeString();
    updateElement('lastUpdate', formatted);
}

/**
 * Format uptime seconds to human-readable string
 */
function formatUptime(seconds) {
    const days = Math.floor(seconds / 86400);
    const hours = Math.floor((seconds % 86400) / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);

    const parts = [];
    if (days > 0) parts.push(`${days}d`);
    if (hours > 0) parts.push(`${hours}h`);
    if (minutes > 0) parts.push(`${minutes}m`);

    return parts.join(' ') || '0m';
}

/**
 * Format timestamp to time string
 */
function formatTime(timestamp) {
    const date = new Date(timestamp * 1000);
    return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
}

/**
 * Format large numbers with commas
 */
function formatNumber(num) {
    return Math.round(num).toLocaleString();
}

/**
 * Format bytes to human-readable string
 */
function formatBytes(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${(bytes / Math.pow(k, i)).toFixed(2)} ${sizes[i]}`;
}

/**
 * Start auto-refresh interval
 */
function startAutoRefresh() {
    setInterval(() => {
        fetchAllMetrics();
    }, CONFIG.refreshInterval);
}
