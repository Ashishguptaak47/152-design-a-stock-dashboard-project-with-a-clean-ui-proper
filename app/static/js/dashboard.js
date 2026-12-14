let currentSymbol = 'AAPL';
let currentPeriod = '1mo';
let priceChartInstance = null;
let rsiChartInstance = null;
let cachedHistory = [];

document.addEventListener('DOMContentLoaded', () => {
  initEventListeners();
  loadWatchlist();
  loadStock(currentSymbol, currentPeriod);
});

function initEventListeners() {
  document.querySelectorAll('.timeframe-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      document.querySelectorAll('.timeframe-btn').forEach(b => {
        b.classList.remove('bg-brand', 'text-white');
        b.classList.add('text-slate-400');
      });
      btn.classList.add('bg-brand', 'text-white');
      btn.classList.remove('text-slate-400');
      currentPeriod = btn.dataset.period;
      loadStock(currentSymbol, currentPeriod);
    });
  });

  document.getElementById('refreshBtn').addEventListener('click', () => {
    loadStock(currentSymbol, currentPeriod);
    loadWatchlist();
  });

  const searchInput = document.getElementById('searchInput');
  const searchResults = document.getElementById('searchResults');
  
  searchInput.addEventListener('input', async (e) => {
    const q = e.target.value.trim();
    if (q.length === 0) {
      searchResults.classList.add('hidden');
      return;
    }
    try {
      const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
      const json = await res.json();
      if (json.success && json.results.length > 0) {
        searchResults.innerHTML = json.results.map(r => `
          <div class="search-item p-3 hover:bg-slate-700 cursor-pointer flex justify-between items-center transition" data-sym="${r.symbol}">
            <span class="font-bold text-white text-sm">${r.symbol}</span>
            <span class="text-xs text-slate-400">${r.name}</span>
          </div>
        `).join('');
        searchResults.classList.remove('hidden');

        searchResults.querySelectorAll('.search-item').forEach(item => {
          item.addEventListener('click', () => {
            currentSymbol = item.dataset.sym;
            loadStock(currentSymbol, currentPeriod);
            searchResults.classList.add('hidden');
            searchInput.value = '';
          });
        });
      } else {
        searchResults.classList.add('hidden');
      }
    } catch (err) {
      console.error('Search error', err);
    }
  });

  document.addEventListener('click', (e) => {
    if (!searchInput.contains(e.target) && !searchResults.contains(e.target)) {
      searchResults.classList.add('hidden');
    }
  });

  document.getElementById('addWatchlistBtn').addEventListener('click', () => {
    const input = document.getElementById('newWatchlistSymbol');
    const sym = input.value.trim().toUpperCase();
    if (sym) {
      addSymbolToWatchlist(sym);
      input.value = '';
    }
  });

  document.getElementById('addWatchlistHeaderBtn').addEventListener('click', () => {
    addSymbolToWatchlist(currentSymbol);
  });

  ['toggleSma20', 'toggleSma50', 'toggleBB'].forEach(id => {
    document.getElementById(id).addEventListener('change', () => {
      renderCharts(cachedHistory);
    });
  });
}

async function loadStock(symbol, period) {
  try {
    const res = await fetch(`/api/stock/${symbol}?period=${period}`);
    const json = await res.json();
    if (!json.success) {
      alert(json.error || 'Failed to fetch stock data');
      return;
    }
    const data = json.data;
    cachedHistory = data.history;
    updateHeaderUI(data.summary);
    renderCharts(data.history);
  } catch (err) {
    console.error('Error loading stock:', err);
  }
}

function updateHeaderUI(summary) {
  document.getElementById('stockSymbol').textContent = summary.symbol;
  document.getElementById('stockName').textContent = summary.name;
  document.getElementById('stockPrice').textContent = `$${summary.price.toFixed(2)}`;

  const isBull = summary.change >= 0;
  const changeEl = document.getElementById('stockChange');
  changeEl.className = `text-sm font-semibold flex items-center gap-1 ${isBull ? 'text-bull' : 'text-bear'}`;
  changeEl.innerHTML = `<i class="fa-solid fa-arrow-trend-${isBull ? 'up' : 'down'}"></i> ${isBull ? '+' : ''}${summary.change.toFixed(2)} (${isBull ? '+' : ''}${summary.changePercent.toFixed(2)}%)`;

  document.getElementById('dayRange').textContent = `$${summary.dayLow.toFixed(2)} - $${summary.dayHigh.toFixed(2)}`;
  document.getElementById('yearRange').textContent = `$${summary.low52.toFixed(2)} - $${summary.high52.toFixed(2)}`;
  document.getElementById('stockVolume').textContent = summary.volume.toLocaleString();
  document.getElementById('stockRSI').textContent = summary.rsi.toFixed(1);
}

function renderCharts(history) {
  if (!history || history.length === 0) return;

  const labels = history.map(h => h.timestamp);
  const closePrices = history.map(h => h.close);
  const sma20 = history.map(h => h.sma20);
  const sma50 = history.map(h => h.sma50);
  const bbUpper = history.map(h => h.bb_upper);
  const bbLower = history.map(h => h.bb_lower);
  const rsi = history.map(h => h.rsi14);

  const showSma20 = document.getElementById('toggleSma20').checked;
  const showSma50 = document.getElementById('toggleSma50').checked;
  const showBB = document.getElementById('toggleBB').checked;

  const datasets = [
    {
      label: 'Close Price',
      data: closePrices,
      borderColor: '#3B82F6',
      backgroundColor: 'rgba(59, 130, 246, 0.08)',
      borderWidth: 2,
      fill: true,
      tension: 0.1,
      pointRadius: 0
    }
  ];

  if (showSma20) {
    datasets.push({
      label: 'SMA 20',
      data: sma20,
      borderColor: '#F59E0B',
      borderWidth: 1.5,
      pointRadius: 0,
      fill: false
    });
  }

  if (showSma50) {
    datasets.push({
      label: 'SMA 50',
      data: sma50,
      borderColor: '#A855F7',
      borderWidth: 1.5,
      pointRadius: 0,
      fill: false
    });
  }

  if (showBB) {
    datasets.push({
      label: 'BB Upper',
      data: bbUpper,
      borderColor: '#06B6D4',
      borderDash: [4, 4],
      borderWidth: 1,
      pointRadius: 0,
      fill: false
    }, {
      label: 'BB Lower',
      data: bbLower,
      borderColor: '#06B6D4',
      borderDash: [4, 4],
      borderWidth: 1,
      pointRadius: 0,
      fill: false
    });
  }

  const ctxPrice = document.getElementById('mainPriceChart').getContext('2d');
  if (priceChartInstance) priceChartInstance.destroy();

  priceChartInstance = new Chart(ctxPrice, {
    type: 'line',
    data: { labels, datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { intersect: false, mode: 'index' },
      plugins: {
        legend: { labels: { color: '#94A3B8', font: { size: 11 } } },
        tooltip: { backgroundColor: '#1E293B', titleColor: '#F8FAFC', bodyColor: '#F8FAFC' }
      },
      scales: {
        x: { grid: { color: 'rgba(51, 65, 85, 0.4)' }, ticks: { color: '#64748B', maxTicksLimit: 8 } },
        y: { grid: { color: 'rgba(51, 65, 85, 0.4)' }, ticks: { color: '#64748B' } }
      }
    }
  });

  const ctxRsi = document.getElementById('rsiChart').getContext('2d');
  if (rsiChartInstance) rsiChartInstance.destroy();

  rsiChartInstance = new Chart(ctxRsi, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'RSI 14',
        data: rsi,
        borderColor: '#EC4899',
        borderWidth: 1.5,
        pointRadius: 0,
        fill: false
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { display: false },
        y: {
          min: 0,
          max: 100,
          grid: { color: 'rgba(51, 65, 85, 0.4)' },
          ticks: { stepSize: 20, color: '#64748B' }
        }
      }
    }
  });
}

async function loadWatchlist() {
  const container = document.getElementById('watchlistContainer');
  try {
    const res = await fetch('/api/watchlist');
    const json = await res.json();
    if (!json.success) return;

    const items = json.watchlist;
    document.getElementById('watchlistCount').textContent = items.length;

    if (items.length === 0) {
      container.innerHTML = `<div class="text-xs text-slate-500 text-center py-4">Watchlist is empty</div>`;
      return;
    }

    container.innerHTML = items.map(item => {
      const isBull = item.change >= 0;
      return `
        <div class="watchlist-row p-2.5 rounded-lg bg-slate-800/60 hover:bg-slate-800 border border-slate-700/60 flex items-center justify-between cursor-pointer transition group" data-sym="${item.symbol}">
          <div class="flex-1">
            <div class="flex items-center gap-2">
              <span class="font-bold text-white text-xs">${item.symbol}</span>
              <span class="text-[10px] text-slate-400 truncate max-w-[80px]">${item.name}</span>
            </div>
            <div class="text-[11px] font-semibold text-slate-300 mt-0.5">$${item.price.toFixed(2)}</div>
          </div>
          <div class="flex items-center gap-3">
            <span class="text-[11px] font-semibold ${isBull ? 'text-bull' : 'text-bear'}">
              ${isBull ? '+' : ''}${item.changePercent.toFixed(2)}%
            </span>
            <button class="remove-sym-btn text-slate-500 hover:text-red-400 opacity-0 group-hover:opacity-100 transition p-1" data-sym="${item.symbol}">
              <i class="fa-solid fa-xmark text-xs"></i>
            </button>
          </div>
        </div>
      `;
    }).join('');

    container.querySelectorAll('.watchlist-row').forEach(row => {
      row.addEventListener('click', (e) => {
        if (e.target.closest('.remove-sym-btn')) return;
        currentSymbol = row.dataset.sym;
        loadStock(currentSymbol, currentPeriod);
      });
    });

    container.querySelectorAll('.remove-sym-btn').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.stopPropagation();
        const sym = btn.dataset.sym;
        await fetch(`/api/watchlist/${sym}`, { method: 'DELETE' });
        loadWatchlist();
      });
    });
  } catch (err) {
    console.error('Error fetching watchlist', err);
  }
}

async function addSymbolToWatchlist(symbol) {
  try {
    await fetch('/api/watchlist', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ symbol })
    });
    loadWatchlist();
  } catch (err) {
    console.error('Error adding symbol:', err);
  }
}
