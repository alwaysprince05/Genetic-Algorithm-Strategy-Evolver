document.addEventListener('DOMContentLoaded', () => {
    // Clock
    setInterval(() => {
        const now = new Date();
        document.getElementById('clock').textContent = now.toLocaleTimeString('en-US', { hour12: false }) + '.' + Math.floor(now.getMilliseconds()/100);
    }, 100);

    const gaForm = document.getElementById('gaForm');
    const runBtn = document.getElementById('runBtn');
    const overlay = document.getElementById('loadingOverlay');
    const systemStatus = document.getElementById('systemStatus');
    
    // Chart instances
    let equityChart, fitnessChart, paramChart;
    
    // Global defaults for HFT style
    Chart.defaults.color = '#848E9C';
    Chart.defaults.font.family = "'Roboto Mono', monospace";
    Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(24, 26, 32, 0.9)';
    Chart.defaults.plugins.tooltip.borderColor = '#2B3139';
    Chart.defaults.plugins.tooltip.borderWidth = 1;
    
    const gridOptions = {
        color: '#2B3139',
        drawBorder: false,
        tickColor: 'transparent'
    };

    // Initialize empty charts so the UI looks complete on load
    initEmptyCharts();

    gaForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const popSize = document.getElementById('popSize').value;
        const generations = document.getElementById('generations').value;
        const mutationRate = document.getElementById('mutationRate').value;
        const marketRegime = document.getElementById('marketRegime').value;
        
        // UI State
        runBtn.disabled = true;
        overlay.classList.remove('hidden');
        systemStatus.textContent = 'COMPUTING...';
        systemStatus.style.color = '#FCD535';
        
        try {
            const response = await fetch('/api/run', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    pop_size: parseInt(popSize),
                    generations: parseInt(generations),
                    mutation_rate: parseFloat(mutationRate),
                    market_regime: marketRegime
                })
            });
            
            const data = await response.json();
            
            updateMetrics(data);
            renderCharts(data);
            
            systemStatus.textContent = 'SYSTEM READY';
            systemStatus.style.color = '#0ECB81';
            
        } catch (error) {
            console.error('Error:', error);
            systemStatus.textContent = 'SYSTEM ERROR';
            systemStatus.style.color = '#F6465D';
        } finally {
            runBtn.disabled = false;
            overlay.classList.add('hidden');
        }
    });
    
    function updateMetrics(data) {
        const retElem = document.getElementById('totalReturn');
        const totalReturn = data.performance.total_return * 100;
        retElem.textContent = totalReturn.toFixed(2) + '%';
        retElem.className = 'metric-value number ' + (totalReturn >= 0 ? 'text-up' : 'text-down');
        
        document.getElementById('sharpeRatio').textContent = data.performance.sharpe.toFixed(2);
        
        const drawElem = document.getElementById('drawdown');
        const drawdown = data.performance.drawdown * 100;
        drawElem.textContent = '-' + drawdown.toFixed(2) + '%';
        drawElem.className = 'metric-value number text-down';

        const winRateElem = document.getElementById('winRate');
        const winRate = data.performance.win_rate * 100;
        winRateElem.textContent = winRate.toFixed(2) + '%';
        winRateElem.className = 'metric-value number ' + (winRate >= 50 ? 'text-up' : 'text-down');

        document.getElementById('numTrades').textContent = data.performance.num_trades;
        
        document.getElementById('bestMaShort').textContent = data.best_params.ma_short;
        document.getElementById('bestMaLong').textContent = data.best_params.ma_long;
        document.getElementById('bestBuyThresh').textContent = data.best_params.buy_threshold.toFixed(4);
        document.getElementById('bestSellThresh').textContent = data.best_params.sell_threshold.toFixed(4);
    }
    
    function renderCharts(data) {
        const labels = Array.from({length: data.equity_curve.length}, (_, i) => i);
        
        // Equity Chart
        if (equityChart) equityChart.destroy();
        equityChart = new Chart(document.getElementById('equityChart'), {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Equity',
                        data: data.equity_curve,
                        borderColor: '#FCD535',
                        borderWidth: 1.5,
                        pointRadius: 0,
                        tension: 0.1,
                        yAxisID: 'y'
                    },
                    {
                        label: 'Asset Price',
                        data: data.price_data,
                        borderColor: '#848E9C',
                        borderWidth: 1,
                        pointRadius: 0,
                        tension: 0.1,
                        borderDash: [5, 5],
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false,
                },
                scales: {
                    x: { grid: gridOptions },
                    y: { grid: gridOptions, position: 'right' },
                    y1: { grid: { display: false }, position: 'left', display: false }
                },
                plugins: { legend: { display: true, position: 'top', align: 'end' } }
            }
        });

        // Fitness Chart
        if (fitnessChart) fitnessChart.destroy();
        fitnessChart = new Chart(document.getElementById('fitnessChart'), {
            type: 'line',
            data: {
                labels: Array.from({length: data.fitness_history.length}, (_, i) => i),
                datasets: [{
                    label: 'Max Fitness',
                    data: data.fitness_history,
                    borderColor: '#0ECB81',
                    borderWidth: 1.5,
                    pointRadius: 2,
                    pointBackgroundColor: '#0ECB81',
                    fill: {
                        target: 'origin',
                        above: 'rgba(14, 203, 129, 0.1)'
                    }
                }]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false,
                },
                scales: { x: { grid: gridOptions }, y: { grid: gridOptions, position: 'right' } },
                plugins: { legend: { display: false } }
            }
        });

        // Parameter Chart
        if (paramChart) paramChart.destroy();
        paramChart = new Chart(document.getElementById('paramChart'), {
            type: 'line',
            data: {
                labels: Array.from({length: data.param_history.ma_short.length}, (_, i) => i),
                datasets: [
                    {
                        label: 'MA_S',
                        data: data.param_history.ma_short,
                        borderColor: '#0ECB81',
                        borderWidth: 1,
                        stepped: true,
                        pointRadius: 0
                    },
                    {
                        label: 'MA_L',
                        data: data.param_history.ma_long,
                        borderColor: '#F6465D',
                        borderWidth: 1,
                        stepped: true,
                        pointRadius: 0
                    }
                ]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false,
                },
                scales: { x: { grid: gridOptions }, y: { grid: gridOptions, position: 'right' } },
                plugins: { legend: { position: 'top', align: 'end' } }
            }
        });
    }

    function initEmptyCharts() {
        const emptyData = {
            labels: [],
            datasets: []
        };
        const emptyOptions = {
            responsive: true, maintainAspectRatio: false,
            scales: { x: { grid: gridOptions }, y: { grid: gridOptions, position: 'right' } },
            plugins: { legend: { display: false } }
        };

        equityChart = new Chart(document.getElementById('equityChart'), {
            type: 'line', data: emptyData, options: emptyOptions
        });
        fitnessChart = new Chart(document.getElementById('fitnessChart'), {
            type: 'line', data: emptyData, options: emptyOptions
        });
        paramChart = new Chart(document.getElementById('paramChart'), {
            type: 'line', data: emptyData, options: emptyOptions
        });
    }

    // Automatically run evolution on initial load so the dashboard is populated
    setTimeout(() => {
        gaForm.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
    }, 100);
});
