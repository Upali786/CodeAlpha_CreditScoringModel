document.addEventListener('DOMContentLoaded', () => {
    
    // Sidebar Toggle
    const sidebarToggle = document.getElementById('sidebar-toggle');
    const sidebar = document.getElementById('sidebar');
    
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', () => {
            sidebar.classList.toggle('collapsed');
            
            // on mobile, toggle active class instead
            if (window.innerWidth <= 768) {
                sidebar.classList.toggle('active');
            }
        });
    }

    // Theme Toggle (Dummy functionality as it's purely dark theme based on request)
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            const icon = themeToggle.querySelector('i');
            if (icon.classList.contains('fa-moon')) {
                icon.classList.replace('fa-moon', 'fa-sun');
                document.body.style.filter = "invert(1) hue-rotate(180deg)";
            } else {
                icon.classList.replace('fa-sun', 'fa-moon');
                document.body.style.filter = "none";
            }
        });
    }

    // Animated Counters
    const counters = document.querySelectorAll('.counter');
    counters.forEach(counter => {
        if (counter.hasAttribute('data-target')) {
            const target = +counter.getAttribute('data-target');
            const duration = 1500; // ms
            const increment = target / (duration / 16); // 60fps
            
            let current = 0;
            const updateCounter = () => {
                current += increment;
                if (current < target) {
                    counter.innerText = Math.ceil(current);
                    requestAnimationFrame(updateCounter);
                } else {
                    counter.innerText = target;
                }
            };
            
            updateCounter();
        }
    });

    // History Table Search and Filter
    const searchInput = document.getElementById('history-search');
    const statusFilter = document.getElementById('status-filter');
    const historyTable = document.getElementById('history-table');

    if (searchInput && historyTable) {
        const filterTable = () => {
            const searchTerm = searchInput.value.toLowerCase();
            const filterValue = statusFilter ? statusFilter.value : 'all';
            const rows = historyTable.querySelectorAll('tbody tr');

            rows.forEach(row => {
                // skip empty state row
                if (row.cells.length === 1) return;

                const text = row.innerText.toLowerCase();
                const status = row.getAttribute('data-status');
                
                const matchesSearch = text.includes(searchTerm);
                const matchesFilter = filterValue === 'all' || status === filterValue;

                if (matchesSearch && matchesFilter) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        };

        searchInput.addEventListener('keyup', filterTable);
        if (statusFilter) statusFilter.addEventListener('change', filterTable);
    }

    // Charts Initialization
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.font.family = "'Inter', sans-serif";

    // Dashboard Charts
    if (window.dashboardData) {
        const distCtx = document.getElementById('distributionChart');
        if (distCtx) {
            new Chart(distCtx, {
                type: 'doughnut',
                data: {
                    labels: dashboardData.pieLabels,
                    datasets: [{
                        data: dashboardData.pieData,
                        backgroundColor: [
                            'rgba(16, 185, 129, 0.8)', // Success green
                            'rgba(239, 68, 68, 0.8)'   // Danger red
                        ],
                        borderColor: [
                            'rgba(16, 185, 129, 1)',
                            'rgba(239, 68, 68, 1)'
                        ],
                        borderWidth: 1,
                        hoverOffset: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'bottom' }
                    },
                    cutout: '70%'
                }
            });
        }

        const trendCtx = document.getElementById('trendChart');
        if (trendCtx) {
            new Chart(trendCtx, {
                type: 'line',
                data: {
                    labels: dashboardData.trendLabels,
                    datasets: [{
                        label: 'Predictions',
                        data: dashboardData.trendData,
                        borderColor: '#0D8ABC',
                        backgroundColor: 'rgba(13, 138, 188, 0.2)',
                        borderWidth: 2,
                        fill: true,
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                        x: { grid: { display: false } }
                    }
                }
            });
        }
    }

    // Analytics ROC Chart
    if (window.analyticsData) {
        const rocCtx = document.getElementById('rocChart');
        if (rocCtx) {
            // Generate dummy ROC curve data
            const labels = [];
            const data = [];
            const baseline = [];
            for (let i = 0; i <= 10; i++) {
                const fpr = i / 10;
                labels.push(fpr.toFixed(1));
                baseline.push(fpr);
                // Simple curve function to approximate ROC visually
                const tpr = Math.pow(fpr, 0.4); 
                data.push(tpr);
            }

            new Chart(rocCtx, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [
                        {
                            label: 'ROC Curve',
                            data: data,
                            borderColor: '#8b5cf6',
                            borderWidth: 3,
                            fill: false,
                            tension: 0.4
                        },
                        {
                            label: 'Baseline',
                            data: baseline,
                            borderColor: 'rgba(255,255,255,0.2)',
                            borderWidth: 2,
                            borderDash: [5, 5],
                            fill: false,
                            tension: 0
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: { title: { display: true, text: 'True Positive Rate' }, min: 0, max: 1.05 },
                        x: { title: { display: true, text: 'False Positive Rate' } }
                    }
                }
            });
        }
    }
});