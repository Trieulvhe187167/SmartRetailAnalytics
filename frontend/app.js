
const API_ROOT = "/api/v1";
const PRODUCTS_PER_PAGE = 6;

const state = {
  role: null,
  loginOpen: false,
  publicView: "home",
  customerView: "home",
  adminView: "dashboard",
  session: {
    email: "",
    country: "",
    customerId: "",
    address: "",
  },
  health: { online: false, message: "Backend offline" },
  products: [],
  productTotal: 0,
  selectedProduct: null,
  publicRecommendations: [],
  customerRecommendations: [],
  productRecommendations: [],
  cart: [],
  cartSummary: null,
  cartRecommendations: [],
  account: null,
  orders: [],
  countries: [],
  dashboard: null,
  countryInsights: null,
  segments: [],
  segmentDetail: null,
  basketRules: null,
  churn: null,
  customer360: null,
  filters: {
    publicSearch: "",
    customerSearch: "",
    publicCountry: new Set(),
    customerCountry: new Set(),

  },
  pagination: {
    publicPage: 1,
    customerPage: 1,
  },
  admin: {
    dataSources: null,
    recommendationCountry: "",
    recommendationSegmentId: "",
    recommendationSearch: "",
    products: [],
    productsTotal: 0,
    editingProductCode: null,
    orders: [],
    ordersTotal: 0,
    orderSummary: null,
  },
};

const els = {};

document.addEventListener("DOMContentLoaded", () => {
  cacheElements();
  bindEvents();
  renderApp();
  initializeApp();
});

function cacheElements() {
  [
    "publicShell", "customerShell", "adminWorkspace", "loginOverlay", "loginForm", "loginRole", "loginEmail", "loginCountry", "loginCustomerId", "loginAddress", "loginRoleHint",
    "publicSearchForm", "publicSearchInput", "publicHeroMetrics", "publicRecommendationBlocks", "publicTopMarkets", "publicCartCount", "publicHeaderSearchForm", "publicHeaderSearchInput", "publicCatalogSearchForm", "publicCatalogSearchInput", "publicCatalogMeta", "publicProductGrid", "publicProductPagination",
    "customerWelcomeLine", "customerHeaderSearchForm", "customerHeaderSearchInput", "customerCartCount", "customerHeroTitle", "customerSegmentBadge", "customerChurnBadge", "customerHeroMetrics", "customerCountryProducts", "customerHomeRecommendations", "customerCatalogSearchForm", "customerProductPagination", "customerCatalogSearchInput", "customerCatalogMeta", "customerProductGrid", "customerProductTitle", "customerProductCode", "customerProductDetail", "customerProductRecommendations", "customerCartItems", "customerCartRecommendations", "customerCartSummary", "customerCheckoutForm", "customerCheckoutEmail", "customerCheckoutCountry", "customerCheckoutAddress", "customerCheckoutPayment", "customerCheckoutCustomerId", "customerCheckoutResult", "customerRefreshOrders", "customerOrdersList", "customerProfileForm", "customerProfileEmail", "customerProfileCountry", "customerProfileAddress", "customerProfileCustomerId", "customerProfileSummary",
    "adminIdentity", "adminMeta", "adminTitle", "adminBackendStatus", "adminDashboardFilterForm", "adminSuggestionTopbar", "adminDashboardCountry", "adminDashboardDateFrom", "adminDashboardDateTo", "adminKpiRow", "adminRevenueChart", "adminTopProducts", "adminCountryForm", "adminCountrySelect", "adminCountryInsight", "adminDataSources", "adminOrdersFilterForm", "adminOrdersStatus", "adminOrdersCountryFilter", "adminOrdersSegmentFilter", "adminOrderSummary", "adminOrdersList", "adminProductForm", "adminProductStockCode", "adminProductName", "adminProductDescription", "adminProductPrice", "adminProductRating", "adminProductReviewCount", "adminProductCountries", "adminProductImageUrl", "adminProductBestSeller", "adminProductReset", "adminProductSearchForm", "adminProductSearch", "adminProductsList", "adminSegmentsList", "adminSegmentTitle", "adminSegmentDetail", "adminBasketRulesForm", "adminBasketStockCode", "adminBasketCountry", "adminBasketConfidence", "adminBasketLift", "adminBasketRules", "adminChurnForm", "adminChurnCustomerId", "adminChurnCountry", "adminChurnRecency", "adminChurnFrequency", "adminChurnMonetary", "adminChurnAov", "adminChurnBasketSize", "adminCustomer360Button", "adminChurnResult", "adminCustomer360", "adminSuggestionForm", "adminSuggestionSearch", "adminSuggestionCountry", "adminSuggestionSegment", "adminSuggestionSummary", "adminSuggestionKpis", "adminSuggestionList", "adminSuggestionReasons", "adminSuggestionTableBody", "toast"
  ].forEach((id) => {
    els[id] = document.getElementById(id);
  });
}

function bindEvents() {
  document.addEventListener("click", handleClick);

  els.loginForm.addEventListener("submit", handleLogin);
  els.loginRole.addEventListener("change", syncRoleChoice);
  els.publicSearchForm.addEventListener("submit", handlePublicHeroSearch);
  els.publicHeaderSearchForm.addEventListener("submit", handlePublicHeroSearch);
  els.publicCatalogSearchForm.addEventListener("submit", handlePublicCatalogSearch);
  els.customerHeaderSearchForm.addEventListener("submit", handleCustomerHeaderSearch);
  els.customerCatalogSearchForm.addEventListener("submit", handleCustomerCatalogSearch);
  els.customerCheckoutForm.addEventListener("submit", handleCustomerCheckout);
  els.customerProfileForm.addEventListener("submit", handleCustomerProfileSave);
  els.customerRefreshOrders.addEventListener("click", () => loadCustomerOrders());

  els.adminDashboardFilterForm.addEventListener("submit", handleAdminDashboardFilter);
  els.adminCountryForm.addEventListener("submit", handleAdminCountryLoad);
  els.adminSuggestionForm.addEventListener("submit", handleAdminSuggestionFilter);
  els.adminOrdersFilterForm.addEventListener("submit", handleAdminOrdersFilter);
  els.adminProductForm.addEventListener("submit", handleAdminProductSubmit);
  els.adminProductReset.addEventListener("click", resetAdminProductForm);
  els.adminProductSearchForm.addEventListener("submit", handleAdminProductSearch);
  els.adminBasketRulesForm.addEventListener("submit", handleAdminBasketRules);
  els.adminChurnForm.addEventListener("submit", handleAdminChurnSubmit);
  els.adminCustomer360Button.addEventListener("click", () => loadCustomer360(els.adminChurnCustomerId.value.trim()));
}

async function initializeApp() {
  await Promise.allSettled([
    loadHealth(),
    loadCountries(),
    loadProducts(),
    loadDashboard(),
    loadSegments(),
    loadAdminDiagnostics(),
  ]);

  if (state.products[0]) {
    await loadGlobalRecommendations(state.products[0].stock_code);
  }

  if (state.countries[0]) {
    await loadCountryInsights(state.countries[0].country, false);
  }

  renderApp();
}

async function api(path, options = {}) {
  const config = { ...options };
  const headers = new Headers(config.headers || {});
  if (config.body && !(config.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
    config.body = JSON.stringify(config.body);
  }
  config.headers = headers;

  let response;
  try {
    response = await fetch(path, config);
  } catch {
    throw new Error("Network error. Start backend and retry.");
  }

  if (!response.ok) {
    const payload = await safeJson(response);
    throw new Error(payload?.detail || payload?.message || `Request failed with ${response.status}`);
  }
  if (response.status === 204) return null;
  return safeJson(response);
}

async function safeJson(response) {
  const text = await response.text();
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    return { raw: text };
  }
}

function buildQuery(params = {}) {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== null && value !== undefined && value !== "") search.set(key, value);
  });
  const query = search.toString();
  return query ? `?${query}` : "";
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function formatCurrency(value) {
  return new Intl.NumberFormat("en-GB", { style: "currency", currency: "GBP", maximumFractionDigits: 2 }).format(Number(value || 0));
}

function formatNumber(value, digits = 0) {
  return new Intl.NumberFormat("en-GB", { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(Number(value || 0));
}

function formatPercent(value) {
  return `${formatNumber(Number(value || 0) * 100, 1)}%`;
}

function formatDateTime(value) {
  if (!value) return "-";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return escapeHtml(value);
  return new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short" }).format(date);
}

function showToast(message, tone = "neutral") {
  els.toast.textContent = message;
  els.toast.classList.add("visible");
  els.toast.style.borderColor = tone === "danger" ? "#efc8c3" : "var(--line)";
  els.toast.style.background = tone === "danger" ? "#fff3f1" : "#ffffff";
  clearTimeout(showToast.timeoutId);
  showToast.timeoutId = setTimeout(() => els.toast.classList.remove("visible"), 3000);
}

function emptyState(message) {
  return `<div class="empty-state">${escapeHtml(message)}</div>`;
}

function productImage(product) {
  return product?.image_url || `${API_ROOT}/products/${encodeURIComponent(product.stock_code)}/image`;
}

function currentCountry() {
  return state.account?.account?.country || state.session.country || state.countryInsights?.country || state.countries[0]?.country || null;
}

function currentCustomerId() {
  return state.account?.account?.customer_id || state.session.customerId || null;
}

function cartCount() {
  return state.cart.reduce((sum, item) => sum + Number(item.quantity || 0), 0);
}

function churnClass(label) {
  const normalized = String(label || "").toLowerCase();
  if (normalized.includes("high")) return "high";
  if (normalized.includes("medium")) return "medium";
  return "low";
}
function syncRoleChoice() {
  const role = els.loginRole.value;
  document.querySelectorAll('[data-role-pick]').forEach((button) => {
    button.classList.toggle('active', button.dataset.rolePick === role);
  });
  els.loginRoleHint.textContent = role === 'admin'
    ? 'Admin role opens the analytics dashboard and operations controls.'
    : 'Customer role saves a demo profile and redirects into the storefront.';
}

function filteredProducts(search) {
  const keyword = String(search || '').trim().toLowerCase();
  return state.products.filter((product) => {
    return !keyword || [product.name, product.description, product.stock_code].some((field) => String(field || '').toLowerCase().includes(keyword));
  });
}


function sortCustomerProducts(products) {
  const countryRank = new Map((state.countryInsights?.top_products || []).map((item, index) => [item.stock_code, index]));
  return [...products].sort((left, right) => {
    const leftCountryRank = countryRank.has(left.stock_code) ? countryRank.get(left.stock_code) : null;
    const rightCountryRank = countryRank.has(right.stock_code) ? countryRank.get(right.stock_code) : null;

    const leftTier = leftCountryRank !== null ? 0 : left.is_best_seller ? 1 : 2;
    const rightTier = rightCountryRank !== null ? 0 : right.is_best_seller ? 1 : 2;

    if (leftTier !== rightTier) return leftTier - rightTier;
    if (leftTier === 0 && rightTier === 0) return leftCountryRank - rightCountryRank;
    return 0;
  });
}
function renderApp() {
  renderVisibility();
  renderPublicShell();
  renderCustomerShell();
  renderAdminShell();
}

function renderVisibility() {
  els.publicShell.classList.toggle('hidden', state.role !== null && state.role !== 'public');
  els.customerShell.classList.toggle('hidden', state.role !== 'customer');
  els.adminWorkspace.classList.toggle('hidden', state.role !== 'admin');
  els.loginOverlay.classList.toggle('hidden', !state.loginOpen);
  document.querySelectorAll('#publicShell .store-view').forEach((view) => view.classList.toggle('active', view.id === `public-view-${state.publicView}`));
  document.querySelectorAll('#customerShell .store-view').forEach((view) => view.classList.toggle('active', view.id === `customer-view-${state.customerView}`));
  document.querySelectorAll('#adminWorkspace .admin-view').forEach((view) => view.classList.toggle('active', view.id === `admin-view-${state.adminView}`));
  document.querySelectorAll('[data-public-view]').forEach((button) => button.classList.toggle('active', button.dataset.publicView === state.publicView));
  document.querySelectorAll('[data-customer-view]').forEach((button) => button.classList.toggle('active', button.dataset.customerView === state.customerView));
  document.querySelectorAll('[data-admin-view]').forEach((button) => button.classList.toggle('active', button.dataset.adminView === state.adminView));
}

function clampPage(page, totalPages) {
  return Math.min(Math.max(page, 1), Math.max(totalPages, 1));
}

function paginateItems(items, page) {
  const totalPages = Math.max(Math.ceil(items.length / PRODUCTS_PER_PAGE), 1);
  const currentPage = clampPage(page, totalPages);
  const start = (currentPage - 1) * PRODUCTS_PER_PAGE;
  return {
    items: items.slice(start, start + PRODUCTS_PER_PAGE),
    currentPage,
    totalPages,
  };
}

function paginationMarkup(currentPage, totalPages, scope) {
  if (totalPages <= 1) return '';
  const prevPage = Math.max(currentPage - 1, 1);
  const nextPage = Math.min(currentPage + 1, totalPages);
  const pageButtons = Array.from({ length: totalPages }, (_, index) => {
    const page = index + 1;
    return `<button type="button" class="page-btn ${page === currentPage ? 'active' : ''}" data-product-page="${page}" data-page-scope="${scope}">${page}</button>`;
  }).join('');
  return `
    <button type="button" class="page-btn nav-btn" data-product-page="${prevPage}" data-page-scope="${scope}" ${currentPage === 1 ? 'disabled' : ''}>&lsaquo;</button>
    ${pageButtons}
    <button type="button" class="page-btn nav-btn" data-product-page="${nextPage}" data-page-scope="${scope}" ${currentPage === totalPages ? 'disabled' : ''}>&rsaquo;</button>
  `;
}
function renderStatusPills() {
  const message = state.health.message;
  const statusClass = `status-pill ${state.health.online ? 'ok' : 'muted'}`;
  if (els.adminBackendStatus) {
    els.adminBackendStatus.textContent = message;
    els.adminBackendStatus.className = statusClass;
  }
}

function renderPublicShell() {
  renderStatusPills();
  renderPublicHome();
  renderPublicProducts();
  els.publicCartCount.textContent = String(cartCount());
}

function renderPublicHome() {
  if (!state.dashboard) {
    els.publicHeroMetrics.innerHTML = emptyState('Không tải được dữ liệu tổng quan.');
    els.publicTopMarkets.innerHTML = emptyState('Country metrics unavailable.');
  } else {
    els.publicHeroMetrics.innerHTML = `
      <article class="stat-box"><span class="section-kicker">Doanh thu</span><strong>${formatCurrency(state.dashboard.kpis.total_revenue)}</strong><span class="metric-caption">Global from cleaned transactions</span></article>
      <article class="stat-box"><span class="section-kicker">Đơn hàng</span><strong>${formatNumber(state.dashboard.kpis.total_orders)}</strong><span class="metric-caption">Transaction volume</span></article>
      <article class="stat-box"><span class="section-kicker">Khách hàng</span><strong>${formatNumber(state.dashboard.kpis.total_customers)}</strong><span class="metric-caption">Khách hàng được theo dõi</span></article>
      <article class="stat-box"><span class="section-kicker">Top quốc gia</span><strong>${escapeHtml((state.dashboard.kpis.top_countries || []).slice(0, 2).join(' / ') || 'n/a')}</strong><span class="metric-caption">Thị trường dẫn đầu</span></article>
    `;

    const maxRevenue = Math.max(...(state.dashboard.revenue_by_country || []).map((item) => item.revenue), 1);
    els.publicTopMarkets.innerHTML = (state.dashboard.revenue_by_country || []).slice(0, 5).map((item) => `
      <article class="rule-card">
        <div class="summary-line"><strong>${escapeHtml(item.country)}</strong><span>${formatCurrency(item.revenue)}</span></div>
        <div class="chart-track"><div class="chart-fill" style="width:${Math.max((item.revenue / maxRevenue) * 100, 6)}%"></div></div>
        <div class="summary-line"><span>${formatNumber(item.orders)} đơn hàng</span><span>${formatNumber(item.customers)} khách hàng</span></div>
      </article>
    `).join('');
  }

  els.publicRecommendationBlocks.innerHTML = state.publicRecommendations.length
    ? state.publicRecommendations.map(recommendationSectionMarkup).join('')
    : emptyState('Global recommendation rules unavailable.');
}

function renderPublicProducts() {
  const products = filteredProducts(state.filters.publicSearch);
  const paginated = paginateItems(products, state.pagination.publicPage);
  state.pagination.publicPage = paginated.currentPage;
  els.publicCatalogMeta.textContent = `${formatNumber(products.length)} s\u1EA3n ph\u1EA9m hi\u1EC3n th\u1ECB. Trang ${paginated.currentPage}/${paginated.totalPages}.`;
  els.publicProductGrid.innerHTML = products.length
    ? paginated.items.map((product) => productCardMarkup(product, { mode: 'public' })).join('')
    : emptyState('\u004b\u0068\u00f4\u006e\u0067 t\u00ec\u006d th\u1ea5y s\u1ea3n ph\u1ea9m ph\u00f9 h\u1ee3p.');
  els.publicProductPagination.innerHTML = products.length
    ? paginationMarkup(paginated.currentPage, paginated.totalPages, 'public')
    : '';
}
function renderCustomerShell() {
  els.customerCartCount.textContent = String(cartCount());
  els.customerWelcomeLine.textContent = state.session.email || 'Hello, shopper';
  els.customerHeroTitle.textContent = state.session.email ? `Xin ch\u00e0o, ${state.session.email}` : 'Xin ch\u00e0o, customer';
  els.customerSegmentBadge.textContent = state.account?.segment?.name || 'Segment unknown';
  els.customerChurnBadge.textContent = state.account?.churn?.label ? `${state.account.churn.label} churn` : 'Churn unknown';
  els.customerChurnBadge.className = `churn-pill ${churnClass(state.account?.churn?.label)}`;
  els.customerProfileEmail.value = state.account?.account?.email || state.session.email || '';
  els.customerProfileCountry.value = state.account?.account?.country || state.session.country || '';
  els.customerProfileAddress.value = state.account?.account?.address || state.session.address || '';
  els.customerProfileCustomerId.value = state.account?.account?.customer_id || state.session.customerId || '';
  els.customerCheckoutEmail.value = state.account?.account?.email || state.session.email || '';
  els.customerCheckoutCountry.value = state.account?.account?.country || state.session.country || '';
  els.customerCheckoutAddress.value = state.account?.account?.address || state.session.address || '';
  els.customerCheckoutCustomerId.value = state.account?.account?.customer_id || state.session.customerId || '';
  renderCustomerHome();
  renderCustomerProducts();
  renderCustomerCart();
  renderCustomerOrders();
  renderCustomerProfile();
}

function renderCustomerHome() {
  els.customerHeroMetrics.innerHTML = `
    <article class="stat-box"><span class="section-kicker">Your country</span><strong>${escapeHtml(currentCountry() || 'Unknown')}</strong><span class="metric-caption">Shipping context</span></article>
    <article class="stat-box"><span class="section-kicker">Cart items</span><strong>${formatNumber(cartCount())}</strong><span class="metric-caption">Current session</span></article>
    <article class="stat-box"><span class="section-kicker">\u0110\u01A1n h\u00e0ng</span><strong>${formatNumber(state.orders.length)}</strong><span class="metric-caption">Stored orders</span></article>
    <article class="stat-box"><span class="section-kicker">Segment</span><strong>${escapeHtml(state.account?.segment?.name || 'Unknown')}</strong><span class="metric-caption">Personalization source</span></article>
  `;

  els.customerCountryProducts.innerHTML = (state.countryInsights?.top_products || []).length
    ? state.countryInsights.top_products.slice(0, 4).map((item) => `
      <article class="mini-card">
        <span class="section-kicker">${escapeHtml(item.stock_code)}</span>
        <h4>${escapeHtml(item.description)}</h4>
        <div class="summary-line"><span>${formatCurrency(item.revenue)}</span><span>${formatNumber(item.quantity)} sp</span></div>
        <div class="summary-line">
          <span class="metric-caption">Top product in ${escapeHtml(currentCountry() || 'your market')}</span>
          <button type="button" class="primary-btn" data-add-cart="${escapeHtml(item.stock_code)}">Th\u00eam v\u00e0o gi\u1ecf</button>
        </div>
      </article>
    `).join('')
    : emptyState('Country insights unavailable.');

  const recommendations = state.cart.length ? state.cartRecommendations : state.customerRecommendations;
  els.customerHomeRecommendations.innerHTML = recommendations.length
    ? recommendations.map(recommendationSectionMarkup).join('')
    : emptyState('Personalized recommendations will appear here.');
}
function renderCustomerProducts() {
  const products = sortCustomerProducts(filteredProducts(state.filters.customerSearch));
  const paginated = paginateItems(products, state.pagination.customerPage);
  state.pagination.customerPage = paginated.currentPage;
  els.customerCatalogMeta.textContent = `${formatNumber(products.length)} s\u1EA3n ph\u1EA9m hi\u1EC3n th\u1ECB. Trang ${paginated.currentPage}/${paginated.totalPages}.`;
  els.customerProductGrid.innerHTML = products.length
    ? paginated.items.map((product) => productCardMarkup(product, { mode: 'customer' })).join('')
    : emptyState('\u004b\u0068\u00f4\u006e\u0067 t\u00ec\u006d th\u1ea5y s\u1ea3n ph\u1ea9m ph\u00f9 h\u1ee3p.');
  els.customerProductPagination.innerHTML = products.length
    ? paginationMarkup(paginated.currentPage, paginated.totalPages, 'customer')
    : '';

  els.customerProductTitle.textContent = state.selectedProduct?.name || 'Select a product';
  els.customerProductCode.textContent = state.selectedProduct?.stock_code || 'Awaiting selection';
  els.customerProductCode.className = `status-pill ${state.selectedProduct ? 'ok' : 'muted'}`;
  els.customerProductDetail.innerHTML = state.selectedProduct ? productDetailMarkup(state.selectedProduct) : emptyState('Choose a product to inspect detail.');
  els.customerProductRecommendations.innerHTML = state.selectedProduct && state.productRecommendations.length
    ? state.productRecommendations.map(recommendationSectionMarkup).join('')
    : emptyState('Recommendation widget is waiting for a selected product.');
}
function renderCustomerCart() {
  if (!state.cart.length) {
    els.customerCartItems.innerHTML = emptyState('Cart is empty. Add products from the catalog or recommendation widgets.');
    els.customerCartSummary.innerHTML = emptyState('Summary appears after adding items.');
    els.customerCartRecommendations.innerHTML = emptyState('Frequently bought together will appear here.');
    return;
  }

  const lines = state.cartSummary?.items || [];
  els.customerCartItems.innerHTML = lines.length
    ? lines.map((line) => `
      <article class="order-card">
        <div class="summary-line"><strong>${escapeHtml(line.name)}</strong><strong>${formatCurrency(line.line_total)}</strong></div>
        <div class="summary-line">
          <span>${escapeHtml(line.stock_code)}</span>
          <div class="qty-control">
            <button type="button" data-cart-adjust="-1" data-stock-code="${escapeHtml(line.stock_code)}">-</button>
            <span>${formatNumber(line.quantity)}</span>
            <button type="button" data-cart-adjust="1" data-stock-code="${escapeHtml(line.stock_code)}">+</button>
          </div>
        </div>
        <button type="button" class="ghost-btn" data-cart-remove="${escapeHtml(line.stock_code)}">Remove</button>
      </article>
    `).join('')
    : emptyState('Cart summary unavailable.');

  if (state.cartSummary) {
    els.customerCartSummary.innerHTML = `
      <div class="summary-grid">
        <article class="stat-box"><span class="section-kicker">Subtotal</span><strong>${formatCurrency(state.cartSummary.subtotal)}</strong></article>
        <article class="stat-box"><span class="section-kicker">Shipping</span><strong>${formatCurrency(state.cartSummary.shipping_fee)}</strong></article>
        <article class="stat-box"><span class="section-kicker">Grand total</span><strong>${formatCurrency(state.cartSummary.grand_total)}</strong></article>
      </div>
    `;
  } else {
    els.customerCartSummary.innerHTML = emptyState('Summary unavailable.');
  }

  els.customerCartRecommendations.innerHTML = state.cartRecommendations.length
    ? state.cartRecommendations.map(recommendationSectionMarkup).join('')
    : emptyState('No cart recommendations returned yet.');
}

function renderCustomerOrders() {
  els.customerOrdersList.innerHTML = state.orders.length
    ? state.orders.map(orderMarkup).join('')
    : emptyState('No orders found for the current account.');
}

function renderCustomerProfile() {
  els.customerProfileSummary.innerHTML = state.account
    ? `
      <div class="summary-grid">
        <article class="stat-box"><span class="section-kicker">Segment</span><strong>${escapeHtml(state.account.segment?.name || 'Unknown')}</strong><span class="metric-caption">Cluster ${escapeHtml(state.account.segment?.id || '-')}</span></article>
        <article class="stat-box"><span class="section-kicker">Churn</span><strong>${escapeHtml(state.account.churn?.label || 'Unknown')}</strong><span class="metric-caption">Score ${formatNumber(state.account.churn?.score || 0, 2)}</span></article>
        <article class="stat-box"><span class="section-kicker">Recency</span><strong>${formatNumber(state.account.rfm?.recency || 0, 1)}</strong><span class="metric-caption">RFM snapshot</span></article>
        <article class="stat-box"><span class="section-kicker">Gi\u00e1 tr\u1ECB</span><strong>${formatCurrency(state.account.rfm?.monetary || 0)}</strong><span class="metric-caption">Customer value</span></article>
      </div>
    `
    : emptyState('Save profile data to load segment and churn info.');
}

function renderAdminShell() {
  renderStatusPills();
  els.adminIdentity.textContent = state.session.email || 'Qu\u1ea3n tr\u1ecb vi\u00ean';
  els.adminMeta.textContent = state.session.country || 'Kh\u00f4ng gian ph\u00e2n t\u00edch';
  const adminTitles = {
    dashboard: 'T\u1ed5ng quan h\u1ec7 th\u1ed1ng',
    recommendations: 'G\u1ee3i \u00fd s\u1ea3n ph\u1ea9m',
    orders: 'Qu\u1ea3n l\u00fd \u0111\u01A1n h\u00e0ng',
    products: 'Qu\u1ea3n l\u00fd s\u1ea3n ph\u1ea9m',
    customers: 'Kh\u00e1ch h\u00e0ng v\u00e0 h\u00e0nh vi',
    operations: 'B\u00e1o c\u00e1o m\u00f4 h\u00ecnh',
  };
  els.adminTitle.textContent = adminTitles[state.adminView] || 'T\u1ed5ng quan h\u1ec7 th\u1ed1ng';
  els.adminDashboardFilterForm.classList.toggle('hidden', state.adminView !== 'dashboard');
  els.adminSuggestionTopbar.classList.toggle('hidden', state.adminView !== 'recommendations');
  renderAdminDashboard();
  renderAdminRecommendations();
  renderAdminOrders();
  renderAdminProducts();
  renderAdminCustomers();
  renderAdminOperations();
}

function renderAdminDashboard() {
  if (!state.dashboard) {
    els.adminKpiRow.innerHTML = emptyState('Kh\u00f4ng t\u1ea3i \u0111\u01b0\u1ee3c d\u1eef li\u1ec7u t\u1ed5ng quan.');
    els.adminRevenueChart.innerHTML = emptyState('Kh\u00f4ng t\u1ea3i \u0111\u01b0\u1ee3c bi\u1ec3u \u0111\u1ed3 doanh thu.');
    els.adminTopProducts.innerHTML = emptyState('Kh\u00f4ng t\u1ea3i \u0111\u01b0\u1ee3c top s\u1ea3n ph\u1ea9m.');
    els.adminCountryInsight.innerHTML = emptyState('Kh\u00f4ng t\u1ea3i \u0111\u01b0\u1ee3c th\u00f4ng tin qu\u1ed1c gia.');
    els.adminDataSources.innerHTML = emptyState('Kh\u00f4ng t\u1ea3i \u0111\u01b0\u1ee3c t\u00ecnh tr\u1ea1ng ngu\u1ed3n d\u1eef li\u1ec7u.');
    return;
  }

  els.adminKpiRow.innerHTML = `
    <article class="stat-box"><span class="section-kicker">Doanh thu</span><strong>${formatCurrency(state.dashboard.kpis.total_revenue)}</strong><span class="metric-caption">KPI to\u00e0n c\u1ee5c</span></article>
    <article class="stat-box"><span class="section-kicker">Kh\u00e1ch h\u00e0ng</span><strong>${formatNumber(state.dashboard.kpis.total_customers)}</strong><span class="metric-caption">Kh\u00e1ch h\u00e0ng \u0111\u01b0\u1ee3c theo d\u00f5i</span></article>
    <article class="stat-box"><span class="section-kicker">\u0110\u01A1n h\u00e0ng</span><strong>${formatNumber(state.admin.orderSummary?.total_orders || state.dashboard.kpis.total_orders)}</strong><span class="metric-caption">\u1ee8ng d\u1ee5ng v\u00e0 analytics</span></article>
    <article class="stat-box"><span class="section-kicker">Top qu\u1ed1c gia</span><strong>${escapeHtml((state.dashboard.kpis.top_countries || []).slice(0, 2).join(' / ') || 'n/a')}</strong><span class="metric-caption">Th\u1ecb tr\u01b0\u1eddng d\u1eabn \u0111\u1ea7u</span></article>
  `;

  const maxRevenue = Math.max(...(state.dashboard.revenue_by_country || []).map((item) => item.revenue), 1);
  els.adminRevenueChart.innerHTML = (state.dashboard.revenue_by_country || []).map((item) => `
    <article class="rule-card">
      <div class="summary-line"><strong>${escapeHtml(item.country)}</strong><span>${formatCurrency(item.revenue)}</span></div>
      <div class="chart-track"><div class="chart-fill" style="width:${Math.max((item.revenue / maxRevenue) * 100, 6)}%"></div></div>
      <div class="summary-line"><span>${formatNumber(item.orders)} đơn hàng</span><span>${formatNumber(item.customers)} khách hàng</span></div>
    </article>
  `).join('');

  els.adminTopProducts.innerHTML = (state.dashboard.top_products || []).slice(0, 6).map((item) => `
    <article class="mini-card">
      <span class="section-kicker">${escapeHtml(item.stock_code)}</span>
      <h4>${escapeHtml(item.description)}</h4>
      <div class="summary-line"><span>${formatCurrency(item.revenue)}</span><span>${formatNumber(item.quantity)} sp</span></div>
    </article>
  `).join('') || emptyState('Kh\u00f4ng c\u00f3 d\u1eef li\u1ec7u top s\u1ea3n ph\u1ea9m.');

  els.adminCountryInsight.innerHTML = state.countryInsights ? countryInsightMarkup(state.countryInsights) : emptyState('Chọn một quốc gia để xem chi tiết.');
  els.adminDataSources.innerHTML = state.admin.dataSources
    ? Object.entries(state.admin.dataSources).map(([name, data]) => `
      <article class="mini-card">
        <div class="summary-line"><strong>${escapeHtml(name)}</strong><span class="status-pill ${data.exists ? 'ok' : 'muted'}">${data.exists ? 'Sẵn sàng' : 'Thiếu'}</span></div>
        <p>${escapeHtml(data.path)}</p>
      </article>
    `).join('')
    : emptyState('Kh\u00f4ng c\u00f3 d\u1eef li\u1ec7u ch\u1ea9n \u0111o\u00e1n.');
}
function ensureAdminSuggestionDefaults() {
  if (!state.admin.recommendationCountry) {
    state.admin.recommendationCountry = state.countryInsights?.country || state.countries[0]?.country || '';
  }
  if (!state.admin.recommendationSegmentId && state.segments.length) {
    const leadSegment = [...state.segments].sort((left, right) => Number(right.customer_count || 0) - Number(left.customer_count || 0))[0];
    state.admin.recommendationSegmentId = leadSegment ? String(leadSegment.cluster_id) : '';
  }

  if (els.adminSuggestionCountry) {
    const countryOptions = state.countries.map((item) => `<option value="${escapeHtml(item.country)}">${escapeHtml(item.country)}</option>`).join('');
    els.adminSuggestionCountry.innerHTML = `<option value="">Ch\u1ecdn qu\u1ed1c gia</option>${countryOptions}`;
    if (state.admin.recommendationCountry) els.adminSuggestionCountry.value = state.admin.recommendationCountry;
  }

  if (els.adminSuggestionSegment) {
    const segmentOptions = state.segments.map((segment) => `<option value="${segment.cluster_id}">${escapeHtml(segment.cluster_name)}</option>`).join('');
    els.adminSuggestionSegment.innerHTML = `<option value="">Ch\u1ecdn ph\u00e2n kh\u00fac</option>${segmentOptions}`;
    if (state.admin.recommendationSegmentId) els.adminSuggestionSegment.value = String(state.admin.recommendationSegmentId);
  }

  if (els.adminSuggestionSearch) {
    els.adminSuggestionSearch.value = state.admin.recommendationSearch || '';
  }
}

function buildAdminSuggestionModel() {
  ensureAdminSuggestionDefaults();

  const selectedCountry = state.admin.recommendationCountry || '';
  const selectedSegment = state.segments.find((segment) => String(segment.cluster_id) === String(state.admin.recommendationSegmentId)) || null;
  const activeCountryInsight = state.countryInsights?.country === selectedCountry ? state.countryInsights : null;
  const searchKeyword = String(state.admin.recommendationSearch || '').trim().toLowerCase();

  const merged = new Map();
  const registerItem = (item, source, rank) => {
    if (!item?.stock_code) return;
    const key = item.stock_code;
    const existing = merged.get(key) || {
      stock_code: key,
      description: item.description,
      countryItem: null,
      segmentItem: null,
      dashboardItem: null,
      sourceLabels: new Set(),
      countryRank: null,
      segmentRank: null,
      dashboardRank: null,
    };

    existing.description = existing.description || item.description;
    existing.sourceLabels.add(source);
    if (source === 'country') {
      existing.countryItem = item;
      existing.countryRank = rank;
    }
    if (source === 'segment') {
      existing.segmentItem = item;
      existing.segmentRank = rank;
    }
    if (source === 'dashboard') {
      existing.dashboardItem = item;
      existing.dashboardRank = rank;
    }
    merged.set(key, existing);
  };

  (activeCountryInsight?.top_products || []).forEach((item, index) => registerItem(item, 'country', index));
  (selectedSegment?.top_products || []).forEach((item, index) => registerItem(item, 'segment', index));
  (state.dashboard?.top_products || []).forEach((item, index) => registerItem(item, 'dashboard', index));

  const items = [...merged.values()].map((entry) => {
    const preferred = entry.countryItem || entry.segmentItem || entry.dashboardItem || {};
    const product = state.admin.products.find((candidate) => candidate.stock_code === entry.stock_code) || state.products.find((candidate) => candidate.stock_code === entry.stock_code) || null;
    const revenue = Number(entry.countryItem?.revenue ?? entry.segmentItem?.revenue ?? entry.dashboardItem?.revenue ?? 0);
    const quantity = Number(entry.countryItem?.quantity ?? entry.segmentItem?.quantity ?? entry.dashboardItem?.quantity ?? 0);
    const orderLines = Number(entry.countryItem?.order_lines ?? entry.segmentItem?.order_lines ?? entry.dashboardItem?.order_lines ?? 0);
    const estimatedCustomers = Math.max(1, Math.round((orderLines || quantity || 1) * (entry.segmentItem ? 0.9 : 0.65)));
    const score = (entry.countryRank !== null ? 500 - (entry.countryRank * 28) : 0)
      + (entry.segmentRank !== null ? 280 - (entry.segmentRank * 20) : 0)
      + (entry.dashboardRank !== null ? 180 - (entry.dashboardRank * 14) : 0)
      + revenue / 250;

    return {
      stock_code: entry.stock_code,
      description: preferred.description || entry.description || product?.name || entry.stock_code,
      revenue,
      quantity,
      estimatedCustomers,
      score,
      image_url: productImage(product || { stock_code: entry.stock_code, image_url: preferred.image_url || null }),
      sourceLabels: [...entry.sourceLabels],
      rankSignals: {
        country: entry.countryRank,
        segment: entry.segmentRank,
        dashboard: entry.dashboardRank,
      },
    };
  }).filter((item) => {
    return !searchKeyword || [item.description, item.stock_code].some((field) => String(field || '').toLowerCase().includes(searchKeyword));
  }).sort((left, right) => right.score - left.score);

  const topBundle = activeCountryInsight?.top_bundles?.[0] || null;
  const marketingRecommendation = activeCountryInsight?.marketing_recommendation || '';
  const totalEstimatedCustomers = items.reduce((sum, item) => sum + item.estimatedCustomers, 0);
  const totalQuantity = items.reduce((sum, item) => sum + item.quantity, 0);

  return {
    country: selectedCountry,
    segment: selectedSegment,
    items,
    leadItem: items[0] || null,
    topBundle,
    marketingRecommendation,
    totalEstimatedCustomers,
    totalQuantity,
  };
}

function renderAdminRecommendations() {
  ensureAdminSuggestionDefaults();
  const model = buildAdminSuggestionModel();
  const segmentName = model.segment?.cluster_name || 'T\u1ea5t c\u1ea3 ph\u00e2n kh\u00fac';
  const countryName = model.country || 'T\u1ea5t c\u1ea3 th\u1ecb tr\u01b0\u1eddng';

  els.adminSuggestionSummary.textContent = `Danh s\u00e1ch s\u1ea3n ph\u1ea9m \u01b0u ti\u00ean cho ${countryName} v\u00e0 nh\u00f3m ${segmentName} \u0111\u01b0\u1ee3c x\u00e2y d\u1ef1ng t\u1eeb country insight, top products v\u00e0 t\u00edn hi\u1ec7u mua k\u00e8m c\u1ee7a d\u1ef1 \u00e1n.`;

  els.adminSuggestionKpis.innerHTML = `
    <article class="stat-box suggestion-kpi-card"><span class="section-kicker">S\u1ed1 s\u1ea3n ph\u1ea9m g\u1ee3i \u00fd</span><strong>${formatNumber(model.items.length)}</strong><span class="metric-caption">Danh s\u00e1ch r\u00fat g\u1ecdn s\u1eb5n s\u00e0ng \u0111\u01b0a v\u00e0o slide</span></article>
    <article class="stat-box suggestion-kpi-card"><span class="section-kicker">S\u1ea3n ph\u1ea9m n\u1ed5i b\u1eadt nh\u1ea5t</span><strong>${formatCurrency(model.leadItem?.revenue || 0)}</strong><span class="metric-caption">${escapeHtml(model.leadItem?.description || 'Ch\u01b0a c\u00f3 d\u1eef li\u1ec7u')}</span></article>
    <article class="stat-box suggestion-kpi-card"><span class="section-kicker">Kh\u00e1ch mua \u01b0\u1edbc t\u00ednh</span><strong>${formatNumber(model.totalEstimatedCustomers)}</strong><span class="metric-caption">T\u1ed5ng h\u1ee3p t\u1eeb order lines v\u00e0 ph\u00e2n kh\u00fac</span></article>
    <article class="stat-box suggestion-kpi-card"><span class="section-kicker">Nh\u00f3m kh\u00e1ch h\u00e0ng</span><strong>${escapeHtml(segmentName)}</strong><span class="metric-caption">Trong b\u1ed1i c\u1ea3nh th\u1ecb tr\u01b0\u1eddng ${escapeHtml(countryName)}</span></article>
  `;

  els.adminSuggestionList.innerHTML = model.items.length
    ? model.items.slice(0, 8).map((item, index) => `
      <article class="suggestion-rank-card">
        <div class="suggestion-rank-head">
          <div>
            <span class="section-kicker">#${index + 1}</span>
            <h4>${escapeHtml(item.description)}</h4>
          </div>
          <span class="suggestion-stock">${escapeHtml(item.stock_code)}</span>
        </div>
        <div class="button-row wrap-row">
          <span class="chip">Doanh thu ${formatCurrency(item.revenue)}</span>
          <span class="chip">S\u1ed1 l\u01b0\u1ee3ng ${formatNumber(item.quantity)}</span>
          <span class="chip">Kh\u00e1ch mua ${formatNumber(item.estimatedCustomers)}</span>
          ${item.sourceLabels.map((label) => `<span class="chip muted-chip">${escapeHtml(label)}</span>`).join('')}
        </div>
      </article>
    `).join('')
    : emptyState('Kh\u00f4ng c\u00f3 s\u1ea3n ph\u1ea9m g\u1ee3i \u00fd ph\u00f9 h\u1ee3p v\u1edbi b\u1ed9 l\u1ecdc hi\u1ec7n t\u1ea1i.');

  const reasons = [];
  if (model.segment) {
    reasons.push(`
      <article class="suggestion-reason-card">
        <div class="summary-line"><strong>${escapeHtml(model.segment.cluster_name)}</strong><span>Di\u1ec5n gi\u1ea3i ph\u00e2n kh\u00fac</span></div>
        <p>${escapeHtml(model.segment.suggested_action || 'Ph\u00e2n kh\u00fac n\u00e0y n\u00ean \u01b0u ti\u00ean c\u00e1c s\u1ea3n ph\u1ea9m c\u00f3 doanh thu \u1ed5n \u0111\u1ecbnh v\u00e0 bundle r\u00f5 r\u00e0ng.')}</p>
      </article>
    `);
  }
  if (model.topBundle) {
    reasons.push(`
      <article class="suggestion-reason-card">
        <div class="summary-line"><strong>${escapeHtml(model.topBundle.antecedents.join(' + '))} -> ${escapeHtml(model.topBundle.consequents.join(' + '))}</strong><span>\u0110\u1ed9 m\u1ea1nh ${formatNumber(model.topBundle.lift, 2)}</span></div>
        <p>${escapeHtml(model.topBundle.reason || 'T\u00edn hi\u1ec7u mua k\u00e8m n\u1ed5i b\u1eadt trong th\u1ecb tr\u01b0\u1eddng \u0111\u00e3 ch\u1ecdn.')}</p>
      </article>
    `);
  }
  if (model.marketingRecommendation) {
    reasons.push(`
      <article class="suggestion-reason-card">
        <div class="summary-line"><strong>G\u1ee3i \u00fd theo th\u1ecb tr\u01b0\u1eddng</strong><span>${escapeHtml(countryName)}</span></div>
        <p>${escapeHtml(model.marketingRecommendation)}</p>
      </article>
    `);
  }

  els.adminSuggestionReasons.innerHTML = reasons.length
    ? reasons.join('')
    : emptyState('Ch\u01b0a c\u00f3 d\u1eef li\u1ec7u di\u1ec5n gi\u1ea3i cho th\u1ecb tr\u01b0\u1eddng v\u00e0 ph\u00e2n kh\u00fac \u0111\u00e3 ch\u1ecdn.');

  els.adminSuggestionTableBody.innerHTML = model.items.length
    ? model.items.map((item, index) => `
      <tr>
        <td>${index + 1}</td>
        <td>${escapeHtml(item.description)}</td>
        <td>${escapeHtml(item.stock_code)}</td>
        <td>${formatCurrency(item.revenue)}</td>
        <td>${formatNumber(item.quantity)}</td>
        <td>${formatNumber(item.estimatedCustomers)}</td>
      </tr>
    `).join('')
    : `<tr><td colspan="6">Kh\u00f4ng c\u00f3 s\u1ea3n ph\u1ea9m ph\u00f9 h\u1ee3p.</td></tr>`;
}
function renderAdminOrders() {
  els.adminOrderSummary.innerHTML = state.admin.orderSummary
    ? `
      <div class="summary-grid">
        <article class="stat-box"><span class="section-kicker">T\u1ed5ng \u0111\u01A1n h\u00e0ng</span><strong>${formatNumber(state.admin.orderSummary.total_orders)}</strong></article>
        <article class="stat-box"><span class="section-kicker">Doanh thu</span><strong>${formatCurrency(state.admin.orderSummary.total_revenue)}</strong></article>
        <article class="stat-box"><span class="section-kicker">Qu\u1ed1c gia</span><strong>${formatNumber((state.admin.orderSummary.country_breakdown || []).length)}</strong></article>
      </div>
    `
    : emptyState('Kh\u00f4ng t\u1ea3i \u0111\u01b0\u1ee3c t\u1ed5ng quan \u0111\u01A1n h\u00e0ng.');

  els.adminOrdersList.innerHTML = state.admin.orders.length
    ? state.admin.orders.map((order) => `
      <article class="order-card">
        <div class="summary-line"><strong>${escapeHtml(order.order_number)}</strong><strong>${formatCurrency(order.grand_total)}</strong></div>
        <div class="summary-line"><span>${escapeHtml(order.email)}</span><span>${escapeHtml(order.country)}</span></div>
        <div class="button-row">
          <span class="status-pill ok">${escapeHtml(order.status)}</span>
          <select data-order-status-select="${escapeHtml(order.order_number)}">
            ${['pending', 'paid', 'shipping', 'done'].map((status) => `<option value="${status}" ${order.status === status ? 'selected' : ''}>${status}</option>`).join('')}
          </select>
          <button type="button" class="ghost-btn" data-order-status-save="${escapeHtml(order.order_number)}">C\u1eadp nh\u1eadt</button>
        </div>
      </article>
    `).join('')
    : emptyState('Kh\u00f4ng c\u00f3 \u0111\u01A1n h\u00e0ng ph\u00f9 h\u1ee3p b\u1ed9 l\u1ecdc hi\u1ec7n t\u1ea1i.');
}

function renderAdminProducts() {
  els.adminProductsList.innerHTML = state.admin.products.length
    ? state.admin.products.map((product) => productCardMarkup(product, { mode: 'admin' })).join('')
    : emptyState('Danh s\u00e1ch s\u1ea3n ph\u1ea9m admin \u0111ang tr\u1ed1ng.');
}

function renderAdminCustomers() {
  els.adminSegmentsList.innerHTML = state.segments.length
    ? state.segments.map((segment) => `
      <article class="rule-card">
        <div class="button-row"><span class="segment-pill">Cluster ${segment.cluster_id}</span><span class="status-pill ok">${escapeHtml(segment.cluster_name)}</span></div>
        <h4>${escapeHtml(segment.suggested_action || 'Ch\u01b0a c\u00f3 h\u00e0nh \u0111\u1ed9ng')}</h4>
        <div class="summary-line"><span>Kh\u00e1ch h\u00e0ng</span><strong>${formatNumber(segment.customer_count)}</strong></div>
        <div class="summary-line"><span>Gi\u00e1 tr\u1ECB</span><strong>${formatCurrency(segment.mean_monetary)}</strong></div>
        <button type="button" class="ghost-btn" data-segment-open="${segment.cluster_id}">Xem chi ti\u1ebft</button>
      </article>
    `).join('')
    : emptyState('Kh\u00f4ng t\u1ea3i \u0111\u01b0\u1ee3c ph\u00e2n kh\u00fac.');

  els.adminSegmentTitle.textContent = state.segmentDetail ? `${state.segmentDetail.cluster_name} (Cluster ${state.segmentDetail.cluster_id})` : 'Ch\u1ecdn m\u1ed9t ph\u00e2n kh\u00fac';
  els.adminSegmentDetail.innerHTML = state.segmentDetail
    ? `
      <div class="summary-grid">
        <article class="stat-box"><span class="section-kicker">Kh\u00e1ch h\u00e0ng</span><strong>${formatNumber(state.segmentDetail.customer_count)}</strong></article>
        <article class="stat-box"><span class="section-kicker">Gi\u00e1 tr\u1ECB \u0111\u01A1n h\u00e0ng TB</span><strong>${formatCurrency(state.segmentDetail.mean_avg_order_value)}</strong></article>
        <article class="stat-box"><span class="section-kicker">K\u00edch th\u01b0\u1edbc gi\u1ecf TB</span><strong>${formatNumber(state.segmentDetail.mean_avg_basket_size, 1)}</strong></article>
      </div>
      <p>${escapeHtml(state.segmentDetail.suggested_action || 'Ch\u01b0a c\u00f3 g\u1ee3i \u00fd h\u00e0nh \u0111\u1ed9ng')}</p>
      <div class="button-row">${(state.segmentDetail.country_presence || []).map((entry) => `<span class="chip">${escapeHtml(entry.country)} ${formatNumber(entry.customer_count)}</span>`).join('')}</div>
      <figure class="report-figure-card admin-segment-figure">
        <img src="/report_assets/pca_customer_segments_merged.png" alt="PCA customer segments report" />
        <figcaption>
          <strong>PCA customer segments</strong>
          <span>Kh\u00f4ng gian 2D minh h\u1ecda vi\u1ec7c t\u00e1ch cluster kh\u00e1ch h\u00e0ng.</span>
        </figcaption>
      </figure>
    `
    : emptyState('Ch\u1ecdn m\u1ed9t ph\u00e2n kh\u00fac \u0111\u1ec3 xem chi ti\u1ebft.');

  els.adminBasketRules.innerHTML = state.basketRules?.items?.length
    ? state.basketRules.items.map((item) => `
      <article class="rule-card">
        <div class="button-row"><span class="chip">Hỗ trợ ${formatPercent(item.support)}</span><span class="chip">Tin cậy ${formatPercent(item.confidence)}</span><span class="chip">Lift ${formatNumber(item.lift, 2)}</span></div>
        <h4>${escapeHtml(item.antecedents.join(', '))} -> ${escapeHtml(item.consequents.join(', '))}</h4>
        <p>${escapeHtml(item.consequent_descriptions.join(' | '))}</p>
      </article>
    `).join('')
    : emptyState('Nh\u1eadp StockCode \u0111\u1ec3 kh\u00e1m ph\u00e1 lu\u1eadt mua k\u00e8m.');

  els.adminChurnResult.innerHTML = state.churn ? churnMarkup(state.churn) : emptyState('Ch\u1ea1y d\u1ef1 \u0111o\u00e1n churn b\u1eb1ng CustomerID ho\u1eb7c b\u1ed9 \u0111\u1eb7c tr\u01b0ng nh\u1eadp tay.');
  els.adminCustomer360.innerHTML = state.customer360 ? customer360Markup(state.customer360) : emptyState('Customer 360 s\u1ebd hi\u1ec7n sau khi t\u1ea3i m\u1ed9t CustomerID h\u1ee3p l\u1ec7.');
}

function renderAdminOperations() {
}

function featuredProducts() {
  if (state.dashboard?.top_products?.length) {
    const mapped = state.dashboard.top_products
      .map((item) => state.products.find((product) => product.stock_code === item.stock_code))
      .filter(Boolean);
    if (mapped.length) return mapped;
  }
  return state.products.filter((product) => product.is_best_seller).length
    ? state.products.filter((product) => product.is_best_seller)
    : state.products;
}

function productCardMarkup(product, options) {
  const mode = options?.mode || 'public';
  const showAdminActions = mode === 'admin';
  const showMetaChips = !['public-home', 'customer-home'].includes(mode);
  return `
    <article class="product-card">
      <img src="${escapeHtml(productImage(product))}" alt="${escapeHtml(product.name)}" />
      <div>
        ${showMetaChips ? `<div class="button-row">
          <span class="chip">${escapeHtml(product.stock_code)}</span>
          ${product.is_best_seller ? '<span class="chip">Best seller</span>' : ''}
        </div>` : ''}
        <h4>${escapeHtml(product.name)}</h4>
        <p>${escapeHtml(product.description || 'No description')}</p>
        <div class="summary-line"><span>${formatCurrency(product.unit_price)}</span><span>Rating ${formatNumber(product.rating, 1)}</span></div>
        <div class="button-row">
          <button type="button" class="primary-btn" data-product-detail="${escapeHtml(product.stock_code)}">Details</button>
          ${showAdminActions
            ? `<button type="button" class="ghost-btn" data-admin-edit="${escapeHtml(product.stock_code)}">Edit</button><button type="button" class="ghost-btn" data-admin-delete="${escapeHtml(product.stock_code)}">Delete</button>`
            : `<button type="button" class="primary-btn" data-add-cart="${escapeHtml(product.stock_code)}">Thêm vào giỏ</button>`}
        </div>
      </div>
    </article>
  `;
}

function productDetailMarkup(product) {
  return `
    <div class="product-detail-shell">
      <div class="product-detail-media"><img src="${escapeHtml(productImage(product))}" alt="${escapeHtml(product.name)}" /></div>
      <div>
        <div class="button-row"><span class="chip">${escapeHtml(product.stock_code)}</span><span class="chip">${escapeHtml(product.source || '\u0111\u01b0\u1ee3c n\u1ea1p')}</span></div>
        <h4>${escapeHtml(product.name)}</h4>
        <p>${escapeHtml(product.description)}</p>
        <div class="summary-line"><span>\u0110\u01A1n gi\u00e1</span><strong>${formatCurrency(product.unit_price)}</strong></div>
        <div class="summary-line"><span>Qu\u1ed1c gia</span><strong>${escapeHtml((product.countries_available || []).join(', ') || 'To\u00e0n c\u1ea7u')}</strong></div>
        <button type="button" class="primary-btn" data-add-cart="${escapeHtml(product.stock_code)}">Thêm vào giỏ</button>
      </div>
    </div>
  `;
}
function recommendationSectionMarkup(section) {
  return `
    <div class="store-section">
      <h4>${escapeHtml(section.title)}</h4>
      ${(section.items || []).map((item) => `
        <article class="rule-card">
          <div class="button-row">
            <span class="chip">${escapeHtml(item.source)}</span>
            ${item.confidence !== null && item.confidence !== undefined ? `<span class="chip">Tin cậy ${formatPercent(item.confidence)}</span>` : ''}
            ${item.lift !== null && item.lift !== undefined ? `<span class="chip">Lift ${formatNumber(item.lift, 2)}</span>` : ''}
          </div>
          <h4>${escapeHtml(item.name)}</h4>
          <p>${escapeHtml(item.reason || item.description)}</p>
          <div class="summary-line"><span>${item.unit_price ? formatCurrency(item.unit_price) : 'Price pending'}</span><button type="button" class="primary-btn" data-add-cart="${escapeHtml(item.stock_code)}">Thêm</button></div>
        </article>
      `).join('')}
    </div>
  `;
}

function countryInsightMarkup(insight) {
  return `
    <div class="store-section">
      <div class="button-row"><span class="chip">${escapeHtml(insight.country)}</span><span class="chip">${escapeHtml(insight.rules_source)}</span></div>
      <p>${escapeHtml(insight.marketing_recommendation || 'Ch\u01b0a c\u00f3 khuy\u1ebfn ngh\u1ecb')}</p>
      <div class="mini-product-grid">
        ${(insight.top_products || []).slice(0, 4).map((item) => `
          <article class="mini-card">
            <span class="section-kicker">${escapeHtml(item.stock_code)}</span>
            <h4>${escapeHtml(item.description)}</h4>
            <div class="summary-line"><span>${formatCurrency(item.revenue)}</span><span>${formatNumber(item.quantity)} sp</span></div>
          </article>
        `).join('')}
      </div>
    </div>
  `;
}

function orderMarkup(order) {
  return `
    <article class="order-card">
      <div class="summary-line"><strong>${escapeHtml(order.order_number)}</strong><strong>${formatCurrency(order.grand_total)}</strong></div>
      <div class="button-row"><span class="chip">${escapeHtml(order.status)}</span><span class="chip">${escapeHtml(order.country)}</span></div>
      <p>${escapeHtml(order.shipping_address || '-')}</p>
      <div class="metric-caption">${formatDateTime(order.created_at)}</div>
    </article>
  `;
}

function churnMarkup(result) {
  return `
    <div class="store-section">
      <div class="button-row">
        ${result.customer_id ? `<span class="chip">CustomerID ${escapeHtml(result.customer_id)}</span>` : ''}
        <span class="churn-pill ${churnClass(result.label)}">${escapeHtml(result.label)}</span>
        <span class="chip">${escapeHtml(result.source)}</span>
      </div>
      <div class="summary-grid">
        <article class="stat-box"><span class="section-kicker">X\u00e1c su\u1ea5t</span><strong>${formatPercent(result.probability)}</strong></article>
        <article class="stat-box"><span class="section-kicker">H\u00e0nh \u0111\u1ed9ng g\u1ee3i \u00fd</span><strong>${escapeHtml(result.recommended_action)}</strong></article>
      </div>
      ${(result.warnings || []).length ? `<div class="empty-state">${result.warnings.map(escapeHtml).join(' | ')}</div>` : ''}
      ${(result.top_factors || []).map((factor) => `
        <article class="mini-card">
          <div class="summary-line"><strong>${escapeHtml(factor.feature)}</strong><span>${escapeHtml(factor.impact)}</span></div>
          <p>${escapeHtml(factor.detail)}</p>
        </article>
      `).join('')}
    </div>
  `;
}

function customer360Markup(model) {
  return `
    <div class="store-section">
      <div class="button-row">
        <span class="chip">${escapeHtml(model.customer_id)}</span>
        <span class="chip">${escapeHtml(model.country)}</span>
        ${model.segment?.cluster_name ? `<span class="segment-pill">${escapeHtml(model.segment.cluster_name)}</span>` : ''}
      </div>
      <div class="summary-grid">
        <article class="stat-box"><span class="section-kicker">Recency</span><strong>${formatNumber(model.rfm.recency, 1)}</strong></article>
        <article class="stat-box"><span class="section-kicker">Tần suất</span><strong>${formatNumber(model.rfm.frequency, 1)}</strong></article>
        <article class="stat-box"><span class="section-kicker">Gi\u00e1 tr\u1ECB</span><strong>${formatCurrency(model.rfm.monetary)}</strong></article>
      </div>
      ${(model.recent_purchases || []).map((purchase) => `
        <article class="order-card">
          <div class="summary-line"><strong>${escapeHtml(purchase.invoice_no)}</strong><span>${formatDateTime(purchase.invoice_date)}</span></div>
          <p>${escapeHtml((purchase.stock_codes || []).join(', '))}</p>
          <div class="summary-line"><span>${formatNumber(purchase.item_count)} s\u1ea3n ph\u1ea9m</span><strong>${formatCurrency(purchase.order_total)}</strong></div>
        </article>
      `).join('')}
    </div>
  `;
}


function extractActionLines(payload) {
  if (Array.isArray(payload.log_lines)) return payload.log_lines;
  if (Array.isArray(payload.notes)) return payload.notes;
  return Object.entries(payload || {}).map(([key, value]) => `${key}: ${JSON.stringify(value)}`);
}

async function loadHealth() {
  try {
    const data = await api('/health');
    state.health = { online: true, message: data?.status ? `Backend ${data.status}` : 'Backend online' };
  } catch {
    state.health = { online: false, message: 'Backend offline' };
  }
}

async function loadCountries() {
  try {
    state.countries = await api(`${API_ROOT}/analytics/countries`);
  } catch {
    state.countries = [];
  }
  const options = state.countries.map((item) => `<option value="${escapeHtml(item.country)}">${escapeHtml(item.country)} (${formatNumber(item.transaction_count)})</option>`).join('');
  els.adminDashboardCountry.innerHTML = `<option value="">T\u1ea5t c\u1ea3 qu\u1ed1c gia</option>${options}`;
  els.adminCountrySelect.innerHTML = `<option value="">Ch\u1ecdn qu\u1ed1c gia</option>${options}`;
  els.adminBasketCountry.innerHTML = `<option value="">To\u00e0n c\u1ea7u</option>${options}`;
}

async function loadProducts(search = '') {
  try {
    const data = await api(`${API_ROOT}/products${buildQuery({ search, limit: 24 })}`);
    state.products = data.items || [];
    state.productTotal = data.total || 0;
  } catch (error) {
    state.products = [];
    state.productTotal = 0;
    showToast(error.message, 'danger');
  }
}

async function loadDashboard(filters = {}) {
  try {
    state.dashboard = await api(`${API_ROOT}/analytics/dashboard${buildQuery(filters)}`);
  } catch (error) {
    state.dashboard = null;
    showToast(error.message, 'danger');
  }
}

async function loadCountryInsights(country, showError = true) {
  if (!country) return;
  try {
    state.countryInsights = await api(`${API_ROOT}/analytics/country-insights${buildQuery({ country })}`);
    state.admin.recommendationCountry = country;
    els.adminCountrySelect.value = country;
    if (els.adminSuggestionCountry) els.adminSuggestionCountry.value = country;
  } catch (error) {
    state.countryInsights = null;
    if (showError) showToast(error.message, 'danger');
  }
}

async function loadGlobalRecommendations(stockCode) {
  try {
    const response = await api(`${API_ROOT}/recommendations/product`, {
      method: 'POST',
      body: { stock_code: stockCode, min_confidence: 0.15, min_lift: 1, limit: 6 },
    });
    state.publicRecommendations = response.sections || [];
  } catch (error) {
    state.publicRecommendations = [];
    showToast(error.message, 'danger');
  }
}

async function loadPersonalizedRecommendations(stockCode) {
  try {
    const response = await api(`${API_ROOT}/recommendations/product`, {
      method: 'POST',
      body: {
        stock_code: stockCode,
        country: currentCountry(),
        customer_id: currentCustomerId(),
        min_confidence: 0.15,
        min_lift: 1,
        limit: 6,
      },
    });
    state.customerRecommendations = response.sections || [];
  } catch (error) {
    state.customerRecommendations = [];
    showToast(error.message, 'danger');
  }
}

async function loadProductDetail(stockCode, switchCustomerView = true) {
  try {
    state.selectedProduct = await api(`${API_ROOT}/products/${encodeURIComponent(stockCode)}`);
    const response = await api(`${API_ROOT}/recommendations/product`, {
      method: 'POST',
      body: {
        stock_code: stockCode,
        country: currentCountry(),
        customer_id: currentCustomerId(),
        min_confidence: 0.15,
        min_lift: 1,
        limit: 6,
      },
    });
    state.productRecommendations = response.sections || [];
    if (state.role === 'customer' && switchCustomerView) state.customerView = 'products';
  } catch (error) {
    showToast(error.message, 'danger');
  }
  renderApp();
}
async function refreshCart() {
  if (!state.cart.length) {
    state.cartSummary = null;
    state.cartRecommendations = [];
    renderApp();
    return;
  }
  try {
    state.cartSummary = await api(`${API_ROOT}/cart/summary`, {
      method: 'POST',
      body: { country: currentCountry(), items: state.cart },
    });
    const response = await api(`${API_ROOT}/recommendations/cart`, {
      method: 'POST',
      body: {
        stock_codes: state.cart.map((item) => item.stock_code),
        country: currentCountry(),
        customer_id: currentCustomerId(),
        min_confidence: 0.15,
        min_lift: 1,
        limit: 6,
      },
    });
    state.cartRecommendations = response.sections || [];
  } catch (error) {
    showToast(error.message, 'danger');
  }
  renderApp();
}

async function saveCustomerProfile(payload) {
  try {
    state.account = await api(`${API_ROOT}/accounts/demo-login`, { method: 'POST', body: payload });
    state.session.email = state.account.account.email;
    state.session.country = state.account.account.country || '';
    state.session.customerId = state.account.account.customer_id || '';
    state.session.address = state.account.account.address || '';
    if (state.products[0]) await loadPersonalizedRecommendations(state.products[0].stock_code);
    if (state.session.country) await loadCountryInsights(state.session.country, false);
    await Promise.allSettled([loadCustomerOrders(), currentCustomerId() ? predictChurn({ customer_id: currentCustomerId() }) : Promise.resolve()]);
  } catch (error) {
    showToast(error.message, 'danger');
  }
}

async function loadCustomerOrders() {
  try {
    if (!state.session.email && !state.session.customerId) {
      state.orders = [];
      return;
    }
    const data = await api(`${API_ROOT}/orders${buildQuery({ email: state.session.email, customer_id: state.session.customerId })}`);
    state.orders = data.items || [];
  } catch (error) {
    state.orders = [];
    showToast(error.message, 'danger');
  }
}

async function loadSegments() {
  try {
    state.segments = await api(`${API_ROOT}/analytics/segments`);
    if (state.segments[0]) state.segmentDetail = await api(`${API_ROOT}/analytics/segments/${state.segments[0].cluster_id}`);
    if (!state.admin.recommendationSegmentId && state.segments.length) {
      const leadSegment = [...state.segments].sort((left, right) => Number(right.customer_count || 0) - Number(left.customer_count || 0))[0];
      state.admin.recommendationSegmentId = leadSegment ? String(leadSegment.cluster_id) : '';
    }
  } catch (error) {
    state.segments = [];
    state.segmentDetail = null;
    showToast(error.message, 'danger');
  }
}

async function loadBasketRules(params) {
  try {
    state.basketRules = await api(`${API_ROOT}/analytics/basket-rules${buildQuery(params)}`);
  } catch (error) {
    state.basketRules = null;
    showToast(error.message, 'danger');
  }
}

async function predictChurn(payload) {
  try {
    state.churn = await api(`${API_ROOT}/churn/predict`, { method: 'POST', body: payload });
  } catch (error) {
    state.churn = null;
    showToast(error.message, 'danger');
  }
}

async function loadCustomer360(customerId) {
  if (!customerId) {
    showToast('CustomerID is required.', 'danger');
    return;
  }
  try {
    state.customer360 = await api(`${API_ROOT}/customers/360/${encodeURIComponent(customerId)}`);
    state.adminView = 'customers';
  } catch (error) {
    state.customer360 = null;
    showToast(error.message, 'danger');
  }
  renderApp();
}

async function loadAdminDiagnostics() {
  try {
    const [dataSources, summary, products, orders] = await Promise.all([
      api(`${API_ROOT}/analytics/data-sources`),
      api(`${API_ROOT}/admin/orders/summary`),
      api(`${API_ROOT}/admin/products`),
      api(`${API_ROOT}/admin/orders`),
    ]);
    state.admin.dataSources = dataSources;
    state.admin.orderSummary = summary;
    state.admin.products = products.items || [];
    state.admin.productsTotal = products.total || 0;
    state.admin.orders = orders.items || [];
    state.admin.ordersTotal = orders.total || 0;
  } catch (error) {
    showToast(error.message, 'danger');
  }
}

async function loadAdminProducts(search = '') {
  try {
    const data = await api(`${API_ROOT}/admin/products${buildQuery({ search, limit: 50 })}`);
    state.admin.products = data.items || [];
  } catch (error) {
    state.admin.products = [];
    showToast(error.message, 'danger');
  }
}

async function loadAdminOrders(filters = {}) {
  try {
    const [orders, summary] = await Promise.all([
      api(`${API_ROOT}/admin/orders${buildQuery({ limit: 50, ...filters })}`),
      api(`${API_ROOT}/admin/orders/summary`),
    ]);
    state.admin.orders = orders.items || [];
    state.admin.orderSummary = summary;
  } catch (error) {
    state.admin.orders = [];
    showToast(error.message, 'danger');
  }
}

function addToCart(stockCode) {
  const item = state.cart.find((entry) => entry.stock_code === stockCode);
  if (item) item.quantity += 1;
  else state.cart.push({ stock_code: stockCode, quantity: 1 });
  showToast(`Added ${stockCode} to cart.`);
  refreshCart();
}







function toggleSetValue(targetSet, value, shouldAdd) {
  if (shouldAdd) targetSet.add(value);
  else targetSet.delete(value);
}
function handleClick(event) {
  const openLogin = event.target.closest('[data-open-login]');
  if (openLogin) {
    state.loginOpen = true;
    renderVisibility();
    return;
  }

  if (event.target.closest('[data-close-login]')) {
    state.loginOpen = false;
    renderVisibility();
    return;
  }

  const rolePick = event.target.closest('[data-role-pick]');
  if (rolePick) {
    els.loginRole.value = rolePick.dataset.rolePick;
    syncRoleChoice();
    return;
  }

  const publicView = event.target.closest('[data-public-view]');
  if (publicView) {
    state.publicView = publicView.dataset.publicView;
    renderVisibility();
    return;
  }

  const customerView = event.target.closest('[data-customer-view]');
  if (customerView) {
    state.customerView = customerView.dataset.customerView;
    renderVisibility();
    return;
  }


  const pageButton = event.target.closest('[data-product-page]');
  if (pageButton) {
    const page = Number(pageButton.dataset.productPage || 1);
    const scope = pageButton.dataset.pageScope;
    if (scope === 'public') {
      state.pagination.publicPage = page;
      renderPublicProducts();
    } else if (scope === 'customer') {
      state.pagination.customerPage = page;
      renderCustomerProducts();
    }
    return;
  }
  const adminView = event.target.closest('[data-admin-view]');
  if (adminView) {
    state.adminView = adminView.dataset.adminView;
    renderApp();
    return;
  }

  if (event.target.closest('[data-logout]')) {
    state.role = null;
    state.loginOpen = false;
    state.customerView = 'home';
    state.adminView = 'dashboard';
    renderApp();
    return;
  }

  const productDetail = event.target.closest('[data-product-detail]');
  if (productDetail) {
    loadProductDetail(productDetail.dataset.productDetail, true);
    return;
  }


  if (event.target.closest('[data-clear-product-detail]')) {
    state.selectedProduct = null;
    state.productRecommendations = [];
    renderCustomerProducts();
    return;
  }
  const addCart = event.target.closest('[data-add-cart]');
  if (addCart) {
    addToCart(addCart.dataset.addCart);
    return;
  }

  const cartAdjust = event.target.closest('[data-cart-adjust]');
  if (cartAdjust) {
    const delta = Number(cartAdjust.dataset.cartAdjust);
    const stockCode = cartAdjust.dataset.stockCode;
    const item = state.cart.find((entry) => entry.stock_code === stockCode);
    if (item) {
      item.quantity += delta;
      if (item.quantity <= 0) state.cart = state.cart.filter((entry) => entry.stock_code !== stockCode);
      refreshCart();
    }
    return;
  }

  const cartRemove = event.target.closest('[data-cart-remove]');
  if (cartRemove) {
    state.cart = state.cart.filter((entry) => entry.stock_code !== cartRemove.dataset.cartRemove);
    refreshCart();
    return;
  }

  const adminEdit = event.target.closest('[data-admin-edit]');
  if (adminEdit) {
    startAdminProductEdit(adminEdit.dataset.adminEdit);
    return;
  }

  const adminDelete = event.target.closest('[data-admin-delete]');
  if (adminDelete) {
    deleteAdminProduct(adminDelete.dataset.adminDelete);
    return;
  }

  const segmentOpen = event.target.closest('[data-segment-open]');
  if (segmentOpen) {
    loadSegmentDetail(segmentOpen.dataset.segmentOpen);
    return;
  }

  const orderSave = event.target.closest('[data-order-status-save]');
  if (orderSave) {
    const orderNumber = orderSave.dataset.orderStatusSave;
    const select = document.querySelector(`[data-order-status-select="${CSS.escape(orderNumber)}"]`);
    if (select) updateAdminOrderStatus(orderNumber, select.value);
  }
}

async function handleLogin(event) {
  event.preventDefault();
  state.role = els.loginRole.value;
  state.session.email = els.loginEmail.value.trim();
  state.session.country = els.loginCountry.value.trim();
  state.session.customerId = els.loginCustomerId.value.trim();
  state.session.address = els.loginAddress.value.trim();
  state.loginOpen = false;

  if (state.role === 'customer') {
    await saveCustomerProfile({
      email: state.session.email,
      country: state.session.country || null,
      address: state.session.address || null,
      customer_id: state.session.customerId || null,
    });
    state.customerView = 'home';
  }

  if (state.role === 'admin') {
    state.account = null;
    state.adminView = 'dashboard';
  }

  renderApp();
}

async function handlePublicHeroSearch(event) {
  event.preventDefault();
  state.publicView = 'products';
  state.pagination.publicPage = 1;
  const headerSearchValue = els.publicHeaderSearchInput?.value.trim() || '';
  const heroSearchValue = els.publicSearchInput.value.trim();
  state.filters.publicSearch = headerSearchValue || heroSearchValue;
  els.publicSearchInput.value = state.filters.publicSearch;
  els.publicHeaderSearchInput.value = state.filters.publicSearch;
  els.publicCatalogSearchInput.value = state.filters.publicSearch;
  await loadProducts(state.filters.publicSearch);
  renderApp();
}

async function handlePublicCatalogSearch(event) {
  event.preventDefault();
  state.pagination.publicPage = 1;
  state.filters.publicSearch = els.publicCatalogSearchInput.value.trim();
  await loadProducts(state.filters.publicSearch);
  renderPublicProducts();
}

async function handleCustomerHeaderSearch(event) {
  event.preventDefault();
  state.customerView = 'products';
  state.pagination.customerPage = 1;
  state.filters.customerSearch = els.customerHeaderSearchInput.value.trim();
  els.customerCatalogSearchInput.value = state.filters.customerSearch;
  await loadProducts(state.filters.customerSearch);
  renderApp();
}

async function handleCustomerCatalogSearch(event) {
  event.preventDefault();
  state.pagination.customerPage = 1;
  state.filters.customerSearch = els.customerCatalogSearchInput.value.trim();
  await loadProducts(state.filters.customerSearch);
  renderCustomerProducts();
}

async function handleCustomerCheckout(event) {
  event.preventDefault();
  if (!state.cart.length) {
    showToast('Add products before checkout.', 'danger');
    return;
  }

  try {
    const result = await api(`${API_ROOT}/checkout`, {
      method: 'POST',
      body: {
        email: els.customerCheckoutEmail.value.trim(),
        country: els.customerCheckoutCountry.value.trim(),
        address: els.customerCheckoutAddress.value.trim(),
        payment_method: els.customerCheckoutPayment.value,
        customer_id: els.customerCheckoutCustomerId.value.trim() || null,
        items: state.cart,
      },
    });
    state.cart = [];
    state.cartSummary = null;
    state.cartRecommendations = [];
    els.customerCheckoutResult.innerHTML = `<article class="rule-card"><h4>${escapeHtml(result.message)}</h4><p>Order ${escapeHtml(result.order.order_number)} created for ${formatCurrency(result.order.grand_total)}</p></article>`;
    await loadCustomerOrders();
    showToast(`Order ${result.order.order_number} created.`);
  } catch (error) {
    showToast(error.message, 'danger');
  }
  renderApp();
}

async function handleCustomerProfileSave(event) {
  event.preventDefault();
  await saveCustomerProfile({
    email: els.customerProfileEmail.value.trim(),
    country: els.customerProfileCountry.value.trim() || null,
    address: els.customerProfileAddress.value.trim() || null,
    customer_id: els.customerProfileCustomerId.value.trim() || null,
  });
  showToast('Customer profile saved.');
  renderApp();
}

async function handleAdminDashboardFilter(event) {
  event.preventDefault();
  await loadDashboard({ country: els.adminDashboardCountry.value, date_from: els.adminDashboardDateFrom.value, date_to: els.adminDashboardDateTo.value });
  renderAdminDashboard();
}

async function handleAdminCountryLoad(event) {
  event.preventDefault();
  await loadCountryInsights(els.adminCountrySelect.value);
  renderAdminDashboard();
}

async function handleAdminSuggestionFilter(event) {
  event.preventDefault();
  state.admin.recommendationSearch = els.adminSuggestionSearch.value.trim();
  state.admin.recommendationCountry = els.adminSuggestionCountry.value;
  state.admin.recommendationSegmentId = els.adminSuggestionSegment.value;
  if (state.admin.recommendationCountry) {
    await loadCountryInsights(state.admin.recommendationCountry);
  }
  renderApp();
}
async function handleAdminOrdersFilter(event) {
  event.preventDefault();
  await loadAdminOrders({ status: els.adminOrdersStatus.value, country: els.adminOrdersCountryFilter.value.trim(), segment: els.adminOrdersSegmentFilter.value.trim() });
  renderAdminOrders();
}
function adminProductPayload() {
  return {
    stock_code: els.adminProductStockCode.value.trim(),
    name: els.adminProductName.value.trim(),
    description: els.adminProductDescription.value.trim(),
    unit_price: Number(els.adminProductPrice.value),
    image_url: els.adminProductImageUrl.value.trim() || null,
    rating: Number(els.adminProductRating.value || 4),
    review_count: Number(els.adminProductReviewCount.value || 0),
    is_best_seller: els.adminProductBestSeller.checked,
    countries_available: els.adminProductCountries.value.split(',').map((item) => item.trim()).filter(Boolean),
    source: 'admin_manual',
  };
}

async function handleAdminProductSubmit(event) {
  event.preventDefault();
  try {
    if (state.admin.editingProductCode) {
      const payload = adminProductPayload();
      delete payload.stock_code;
      await api(`${API_ROOT}/admin/products/${encodeURIComponent(state.admin.editingProductCode)}`, { method: 'PATCH', body: payload });
      showToast(`Updated ${state.admin.editingProductCode}.`);
    } else {
      await api(`${API_ROOT}/admin/products`, { method: 'POST', body: adminProductPayload() });
      showToast('Product created.');
    }
    resetAdminProductForm();
    await loadAdminProducts(els.adminProductSearch.value.trim());
  } catch (error) {
    showToast(error.message, 'danger');
  }
  renderAdminProducts();
}

function resetAdminProductForm() {
  state.admin.editingProductCode = null;
  els.adminProductForm.reset();
  els.adminProductRating.value = '4.0';
  els.adminProductReviewCount.value = '0';
  els.adminProductStockCode.disabled = false;
}

async function handleAdminProductSearch(event) {
  event.preventDefault();
  await loadAdminProducts(els.adminProductSearch.value.trim());
  renderAdminProducts();
}

function startAdminProductEdit(stockCode) {
  const product = state.admin.products.find((item) => item.stock_code === stockCode);
  if (!product) return;
  state.admin.editingProductCode = stockCode;
  state.adminView = 'products';
  els.adminProductStockCode.value = product.stock_code;
  els.adminProductName.value = product.name;
  els.adminProductDescription.value = product.description;
  els.adminProductPrice.value = Number(product.unit_price);
  els.adminProductRating.value = Number(product.rating);
  els.adminProductReviewCount.value = Number(product.review_count);
  els.adminProductCountries.value = (product.countries_available || []).join(', ');
  els.adminProductImageUrl.value = product.image_url || '';
  els.adminProductBestSeller.checked = Boolean(product.is_best_seller);
  els.adminProductStockCode.disabled = true;
  renderVisibility();
}

async function deleteAdminProduct(stockCode) {
  try {
    await api(`${API_ROOT}/admin/products/${encodeURIComponent(stockCode)}`, { method: 'DELETE' });
    await loadAdminProducts(els.adminProductSearch.value.trim());
    showToast(`Deleted ${stockCode}.`);
  } catch (error) {
    showToast(error.message, 'danger');
  }
  renderAdminProducts();
}

async function handleAdminBasketRules(event) {
  event.preventDefault();
  await loadBasketRules({ stock_code: els.adminBasketStockCode.value.trim(), country: els.adminBasketCountry.value, min_confidence: els.adminBasketConfidence.value, min_lift: els.adminBasketLift.value });
  renderAdminCustomers();
}

async function loadSegmentDetail(clusterId) {
  try {
    state.segmentDetail = await api(`${API_ROOT}/analytics/segments/${clusterId}`);
    state.adminView = 'customers';
  } catch (error) {
    showToast(error.message, 'danger');
  }
  renderApp();
}

async function handleAdminChurnSubmit(event) {
  event.preventDefault();
  const customerId = els.adminChurnCustomerId.value.trim();
  const hasFeatures = [els.adminChurnCountry.value, els.adminChurnRecency.value, els.adminChurnFrequency.value, els.adminChurnMonetary.value, els.adminChurnAov.value, els.adminChurnBasketSize.value].some((value) => String(value).trim() !== '');
  const payload = { customer_id: customerId || null };
  if (hasFeatures) {
    payload.features = {
      country: els.adminChurnCountry.value.trim(),
      recency: Number(els.adminChurnRecency.value || 0),
      frequency: Number(els.adminChurnFrequency.value || 0),
      monetary: Number(els.adminChurnMonetary.value || 0),
      avg_order_value: Number(els.adminChurnAov.value || 0),
      avg_basket_size: Number(els.adminChurnBasketSize.value || 0),
    };
  }
  await predictChurn(payload);
  renderAdminCustomers();
}


async function updateAdminOrderStatus(orderNumber, status) {
  try {
    await api(`${API_ROOT}/admin/orders/${encodeURIComponent(orderNumber)}/status`, { method: 'PATCH', body: { status } });
    await loadAdminOrders({ status: els.adminOrdersStatus.value, country: els.adminOrdersCountryFilter.value.trim(), segment: els.adminOrdersSegmentFilter.value.trim() });
    showToast(`Order ${orderNumber} updated.`);
  } catch (error) {
    showToast(error.message, 'danger');
  }
  renderAdminOrders();
}




















































