param(
  [string]$BaseUrl = "http://127.0.0.1:8000",
  [switch]$SkipBootstrap
)

$ErrorActionPreference = "Stop"

function Invoke-Api {
  param(
    [string]$Method,
    [string]$Path,
    [object]$Body = $null
  )

  $params = @{
    Method = $Method
    Uri = "$BaseUrl$Path"
  }

  if ($null -ne $Body) {
    $params.ContentType = "application/json"
    $params.Body = ($Body | ConvertTo-Json -Depth 8)
  }

  Invoke-RestMethod @params
}

$checks = @()

$health = Invoke-Api -Method GET -Path "/health"
$checks += "health: $($health.status)"

if (-not $SkipBootstrap) {
  $bootstrap = Invoke-Api -Method POST -Path "/api/v1/admin/bootstrap" -Body @{ reset_catalog = $false; reset_registry = $false }
  $checks += "bootstrap: $($bootstrap.status)"
}

$demoSeed = Invoke-Api -Method POST -Path "/api/v1/admin/demo/seed" -Body @{ reset_existing = $true }
$checks += "demo accounts: $($demoSeed.accounts.Count)"
$checks += "demo orders: $($demoSeed.order_numbers.Count)"

$summary = Invoke-Api -Method GET -Path "/api/v1/admin/orders/summary"
$checks += "orders summary total_orders: $($summary.total_orders)"

$dashboard = Invoke-Api -Method GET -Path "/api/v1/analytics/dashboard"
$checks += "dashboard customers: $($dashboard.kpis.total_customers)"

$customer360 = Invoke-Api -Method GET -Path "/api/v1/customers/360/12346"
$checks += "customer360 segment: $($customer360.segment.cluster_name)"

$churn = Invoke-Api -Method POST -Path "/api/v1/churn/predict" -Body @{ customer_id = "12346" }
$checks += "churn label: $($churn.label)"

$cart = Invoke-Api -Method POST -Path "/api/v1/cart/summary" -Body @{ country = "United Kingdom"; items = @(@{ stock_code = "85123A"; quantity = 1 }) }
$checks += "cart total: $($cart.grand_total)"

$recommendations = Invoke-Api -Method POST -Path "/api/v1/recommendations/product" -Body @{ stock_code = "85123A"; country = "United Kingdom"; customer_id = "12346"; limit = 4 }
$checks += "product rec sections: $($recommendations.sections.Count)"

$checks | ForEach-Object { Write-Output $_ }
