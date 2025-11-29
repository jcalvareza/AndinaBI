// Configuración de gráficos usando Chart.js

let salesChart, categoryChart, regionChart, portfolioChart;

// Estado global de filtros
let activeFilters = {
    region: null,
    category: null
};

// Datos para diferentes períodos
const salesData = {
    '1Y': {
        labels: ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'],
        data: [1200, 1350, 1250, 1400, 1550, 1600, 1500, 1700, 1800, 1900, 2100, 2300]
    },
    '6M': {
        labels: ['Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'],
        data: [1500, 1700, 1800, 1900, 2100, 2300]
    },
    '3M': {
        labels: ['Oct', 'Nov', 'Dic'],
        data: [1900, 2100, 2300]
    }
};

document.addEventListener('DOMContentLoaded', function () {
    initCharts();
});

function initCharts() {
    // 1. Tendencia de Ventas
    const ctxSales = document.getElementById('salesTrendChart').getContext('2d');
    salesChart = new Chart(ctxSales, {
        type: 'line',
        data: {
            labels: salesData['1Y'].labels,
            datasets: [{
                label: 'Ventas (MM)',
                data: salesData['1Y'].data,
                borderColor: '#2563eb',
                tension: 0.4,
                fill: true,
                backgroundColor: 'rgba(37, 99, 235, 0.1)',
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } }
        }
    });

    // 2. Mix de Categorías
    const ctxCategory = document.getElementById('categoryMixChart').getContext('2d');
    categoryChart = new Chart(ctxCategory, {
        type: 'doughnut',
        data: {
            labels: ['Tecnología', 'Herramientas', 'Materiales', 'Repuestos', 'Eléctricos'],
            datasets: [{
                data: [35, 25, 20, 15, 5],
                backgroundColor: ['#2563eb', '#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe'],
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            onClick: (e, elements) => handleChartClick(e, elements, 'category')
        }
    });

    // 3. Ventas por Región
    const ctxRegion = document.getElementById('regionChart').getContext('2d');
    regionChart = new Chart(ctxRegion, {
        type: 'bar',
        data: {
            labels: ['Bogotá', 'Antioquia', 'Valle', 'Caribe', 'Santander'],
            datasets: [{
                label: 'Ventas (MM)',
                data: [4500, 3200, 2800, 2100, 1500],
                backgroundColor: '#2563eb',
                borderRadius: 5,
                hoverBackgroundColor: '#1e40af'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            onClick: (e, elements) => handleChartClick(e, elements, 'region'),
            plugins: { legend: { display: false } }
        }
    });

    // 4. Cartera
    const ctxPortfolio = document.getElementById('portfolioChart').getContext('2d');
    portfolioChart = new Chart(ctxPortfolio, {
        type: 'pie',
        data: {
            labels: ['Al día', '1-30 días', '31-60 días', '> 90 días'],
            datasets: [{
                data: [70, 15, 10, 5],
                backgroundColor: ['#10b981', '#f59e0b', '#f97316', '#ef4444'],
                hoverOffset: 8
            }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    });
}

// Manejo de clicks en gráficos para cross-filtering
function handleChartClick(event, elements, type) {
    if (elements.length === 0) return;

    const index = elements[0].index;
    const chart = type === 'category' ? categoryChart : regionChart;
    const label = chart.data.labels[index];

    // Toggle filtro
    if (activeFilters[type] === label) {
        activeFilters[type] = null;
    } else {
        activeFilters[type] = label;
    }

    applyFilters();
}

// Aplicar filtros cruzados
function applyFilters() {
    const hasFilters = activeFilters.region || activeFilters.category;
    document.getElementById('btnResetFilters').style.display = hasFilters ? 'flex' : 'none';

    // Simular filtrado de datos
    const factor = (activeFilters.region ? 0.6 : 1) * (activeFilters.category ? 0.7 : 1);
    const currentLabels = salesChart.data.labels;
    const baseValues = salesData['1Y'].data.slice(-currentLabels.length);
    const newSalesData = baseValues.map(v => Math.round(v * factor * (0.9 + Math.random() * 0.2)));

    salesChart.data.datasets[0].data = newSalesData;
    salesChart.update('active');

    // Actualizar colores
    updateChartColors(regionChart, activeFilters.region);
    updateChartColors(categoryChart, activeFilters.category);
}

// Actualizar colores de gráficos según selección
function updateChartColors(chart, activeLabel) {
    const defaultColors = chart.config.type === 'doughnut'
        ? ['#2563eb', '#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe']
        : '#2563eb';
    const activeColor = '#1e40af';
    const inactiveColor = '#cbd5e1';

    if (!activeLabel) {
        chart.data.datasets[0].backgroundColor = defaultColors;
    } else {
        const colors = chart.data.labels.map(label =>
            label === activeLabel ? activeColor : inactiveColor
        );
        chart.data.datasets[0].backgroundColor = colors;
    }

    chart.update('active');
}

// Resetear filtros
function resetFilters() {
    activeFilters = { region: null, category: null };
    applyFilters();
}

// Actualizar período de ventas (FUNCIONALIDAD COMPLETA)
function updateSalesPeriod(period) {
    // Actualizar botones
    document.querySelectorAll('.btn-filter').forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');

    // 1. Actualizar gráfico de ventas
    const newData = salesData[period];
    salesChart.data.labels = newData.labels;
    salesChart.data.datasets[0].data = newData.data;
    salesChart.update('active');

    // 2. Simular cambio en gráfico de categorías
    const periodFactors = {
        '1Y': [35, 25, 20, 15, 5],
        '6M': [38, 23, 19, 14, 6],
        '3M': [40, 22, 18, 13, 7]
    };

    categoryChart.data.datasets[0].data = periodFactors[period];
    categoryChart.update('active');

    // 3. Simular cambio en gráfico de regiones
    const regionFactors = {
        '1Y': [4500, 3200, 2800, 2100, 1500],
        '6M': [4800, 3100, 2700, 2200, 1400],
        '3M': [5000, 3000, 2600, 2300, 1300]
    };

    regionChart.data.datasets[0].data = regionFactors[period];
    regionChart.update('active');

    // 4. Mostrar notificación
    const periodNames = { '1Y': '1 Año', '6M': '6 Meses', '3M': '3 Meses' };
    showNotification(`Dashboard actualizado: ${periodNames[period]}`);
}

// Mostrar notificación temporal
function showNotification(message) {
    let notification = document.getElementById('dashboard-notification');
    if (!notification) {
        notification = document.createElement('div');
        notification.id = 'dashboard-notification';
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #2563eb;
            color: white;
            padding: 12px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            z-index: 1000;
            opacity: 0;
            transition: opacity 0.3s;
            font-family: 'Inter', sans-serif;
            font-weight: 600;
        `;
        document.body.appendChild(notification);
    }

    notification.textContent = message;
    notification.style.opacity = '1';

    setTimeout(() => {
        notification.style.opacity = '0';
    }, 2000);
}

// Navegación por páginas
function showPage(pageId) {
    const titles = {
        'summary': 'Resumen Ejecutivo',
        'sales': 'Análisis de Ventas',
        'inventory': 'Gestión de Inventario',
        'portfolio': 'Estado de Cartera',
        'financial': 'Reporte Financiero'
    };

    // Actualizar título
    const newTitle = titles[pageId] || 'Dashboard';
    document.querySelector('header h1').textContent = newTitle;

    // Actualizar menú activo
    document.querySelectorAll('.sidebar li').forEach(li => {
        li.classList.remove('active');
        if (li.textContent.includes(newTitle) ||
            (pageId === 'summary' && li.textContent.includes('Resumen')) ||
            (pageId === 'sales' && li.textContent.includes('Ventas')) ||
            (pageId === 'inventory' && li.textContent.includes('Inventario')) ||
            (pageId === 'portfolio' && li.textContent.includes('Cartera')) ||
            (pageId === 'financial' && li.textContent.includes('Finanzas'))) {
            li.classList.add('active');
        }
    });

    // Filtrar elementos con animación
    const elements = document.querySelectorAll('[data-section]');
    elements.forEach(el => {
        const sections = el.getAttribute('data-section').split(' ');
        el.style.opacity = '0';

        setTimeout(() => {
            if (pageId === 'summary' || sections.includes(pageId)) {
                el.style.display = '';
                setTimeout(() => el.style.opacity = '1', 50);
            } else {
                el.style.display = 'none';
            }
        }, 200);
    });
}
