
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import './TransactionsPage.css'
import './BudgetPage.css'

const TEST_USER_ID = 1
const API_URL = 'http://127.0.0.1:8000'

const months = [
  'January', 'February', 'March', 'April',
  'May', 'June', 'July', 'August',
  'September', 'October', 'November', 'December',
]

const formatDate = (date) => {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')

  return `${year}-${month}-${day}`
}

function BudgetPage() {
  const today = new Date()

  const [selectedMonth, setSelectedMonth] = useState(
    today.getMonth()
  )

  const [selectedYear, setSelectedYear] = useState(
    today.getFullYear()
  )

  const [budgets, setBudgets] = useState([])
  const [categories, setCategories] = useState([])
  const [transactions, setTransactions] = useState([])

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // Selected month's date range
  const startDate = new Date(
    selectedYear,
    selectedMonth,
    1
  )

  const endDate = new Date(
    selectedYear,
    selectedMonth + 1,
    0
  )

  const monthStart = formatDate(startDate)
  const monthEnd = formatDate(endDate)

  // Fetch all matching transactions across pages
  const fetchMonthlyTransactions = async () => {
    const allTransactions = []
    const batchSize = 100
    let skip = 0
    let totalCount = 0

    do {
      const params = new URLSearchParams({
        user_id: String(TEST_USER_ID),
        start_date: monthStart,
        end_date: monthEnd,
        skip: String(skip),
        limit: String(batchSize),
      })

      const response = await fetch(
        `${API_URL}/transactions/?${params.toString()}`
      )

      if (!response.ok) {
        throw new Error('Failed to fetch transactions')
      }

      const data = await response.json()

      if (!Array.isArray(data)) {
        throw new Error('Unexpected transactions response')
      }

      if (skip === 0) {
        const countHeader = response.headers.get(
          'x-total-count'
        )

        totalCount = countHeader === null
          ? data.length
          : Number(countHeader)
      }

      allTransactions.push(...data)

      if (data.length === 0) {
        break
      }

      skip += data.length

      if (skip >= totalCount) {
        break
      }
    } while (true)

    return allTransactions
  }

  // Fetch budgets, categories and monthly transactions
  useEffect(() => {
    let cancelled = false

    const fetchBudgetData = async () => {
      setLoading(true)
      setError('')

      try {
        const budgetParams = new URLSearchParams({
          user_id: String(TEST_USER_ID),
          skip: '0',
          limit: '500',
        })

        const [
          budgetResponse,
          categoryResponse,
          transactionData,
        ] = await Promise.all([
          fetch(
            `${API_URL}/budgets/?${budgetParams.toString()}`
          ),
          fetch(`${API_URL}/categories/`),
          fetchMonthlyTransactions(),
        ])

        if (!budgetResponse.ok || !categoryResponse.ok) {
          throw new Error('Failed to fetch budget data')
        }

        const budgetData = await budgetResponse.json()
        const categoryData = await categoryResponse.json()

        if (!Array.isArray(budgetData)) {
          throw new Error('Unexpected budgets response')
        }

        if (!Array.isArray(categoryData)) {
          throw new Error('Unexpected categories response')
        }

        if (!cancelled) {
          setBudgets(budgetData)
          setCategories(categoryData)
          setTransactions(transactionData)
        }
      } catch (err) {
        console.error('Error fetching budget data:', err)

        if (!cancelled) {
          setError(
            'Unable to load budget data. Check your backend.'
          )
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    fetchBudgetData()

    return () => {
      cancelled = true
    }
  }, [selectedMonth, selectedYear])

  // Only budgets covering the selected month
  const monthlyBudgets = budgets.filter((budget) => {
    const budgetStart = String(budget.start_date).split('T')[0]
    const budgetEnd = String(budget.end_date).split('T')[0]

    return (
      budgetStart <= monthStart &&
      budgetEnd >= monthEnd &&
      budget.category_id !== 1
    )
  })

  // Calculate total budget
  const totalBudget = monthlyBudgets.reduce(
    (total, budget) =>
      total + Number(budget.amount),
    0
  )

  // Calculate expenses by category
  const spendingByCategory = transactions.reduce(
    (totals, transaction) => {
      if (transaction.transaction_type !== 'expense') {
        return totals
      }

      const categoryId = transaction.category_id

      totals[categoryId] =
        (totals[categoryId] || 0) +
        Number(transaction.amount)

      return totals
    },
    {}
  )

  // Only count spending in budgeted categories
  const budgetedCategoryIds = new Set(
    monthlyBudgets.map(
      (budget) => String(budget.category_id)
    )
  )

  const totalSpent = Object.entries(spendingByCategory)
    .filter(([categoryId]) =>
      budgetedCategoryIds.has(categoryId)
    )
    .reduce(
      (total, [, amount]) => total + amount,
      0
    )

  const remaining = totalBudget - totalSpent

  const percentageUsed = totalBudget > 0
    ? (totalSpent / totalBudget) * 100
    : 0

  return (
    <div className="transactions-page">

      {/* Sidebar */}
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">$</div>
          <span>iSave</span>
        </div>

        <nav>
          <Link to="#">Dashboard</Link>

          <Link to="/transactions">
            Transactions
          </Link>

          <Link className="active" to="/budget">
            Budget
          </Link>

          <Link to="#">Forecast</Link>
          <Link to="#">Scenarios</Link>
        </nav>

        <Link className="logout" to="/">
          Logout
        </Link>

      </aside>

      {/* Main content */}
      <main className="transactions-content">

        {/* Page header */}
        <div className="transactions-header">

          <div className="title-row">
            <h1>Budget</h1>

            <div className="info-tooltip">
              <span className="info-icon">i</span>

              <span className="tooltip-text">
                Set monthly spending limits and track your expenses.
              </span>
            </div>
          </div>

          <button
            className="add-transaction-button"
            type="button"
            disabled
            title="Available after budget creation is implemented"
          >
            + Create Budget
          </button>

        </div>

        {/* Month and year filters */}
        <div className="budget-period">

          <h2>Monthly Budget Overview</h2>

          <div className="budget-date-filters">

            <select
              value={selectedMonth}
              onChange={(event) =>
                setSelectedMonth(Number(event.target.value))
              }
            >
              {months.map((month, index) => (
                <option key={month} value={index}>
                  {month}
                </option>
              ))}
            </select>

            <select
              value={selectedYear}
              onChange={(event) =>
                setSelectedYear(Number(event.target.value))
              }
            >
              {[2024, 2025, 2026, 2027, 2028].map(
                (year) => (
                  <option key={year} value={year}>
                    {year}
                  </option>
                )
              )}
            </select>

          </div>
        </div>

        {/* Summary cards */}
        <div className="summary-cards">

          <div className="summary-card">
            <h3>Total Budget</h3>
            <p>${totalBudget.toFixed(2)}</p>
          </div>

          <div className="summary-card expense-card">
            <h3>Total Spent</h3>
            <p>${totalSpent.toFixed(2)}</p>
          </div>

          <div className="summary-card income-card">
            <h3>Remaining</h3>

            <p className={
              remaining >= 0
                ? 'positive-net'
                : 'negative-net'
            }>
              ${remaining.toFixed(2)}
            </p>
          </div>

        </div>

        {/* Overall budget progress */}
        <div className="budget-section">

          <h2>Overall Budget Usage</h2>

          <div className="budget-progress-track">
            <div
              className="budget-progress-fill"
              style={{
                width: `${Math.min(percentageUsed, 100)}%`,
              }}
            />
          </div>

          <p className="budget-progress-caption">
            {percentageUsed.toFixed(0)}% of budget used
          </p>

        </div>

        {/* Budget categories */}
        <div className="budget-section">

          <h2>Budget by Category</h2>

          {loading ? (
            <div className="budget-empty-state">
              Loading budgets...
            </div>
          ) : error ? (
            <div className="budget-empty-state">
              {error}
            </div>
          ) : monthlyBudgets.length === 0 ? (
            <div className="budget-empty-state">
              No budgets found for this month.
            </div>
          ) : (
            <div className="budget-category-list">

              {monthlyBudgets.map((budget) => {
                const categoryName =
                  categories.find(
                    (category) =>
                      category.id === budget.category_id
                  )?.name ||
                  `Category ${budget.category_id}`

                const budgetLimit = Number(budget.amount)

                const categorySpent =
                  spendingByCategory[budget.category_id] || 0

                const categoryRemaining =
                  budgetLimit - categorySpent

                const categoryPercentage = budgetLimit > 0
                  ? (categorySpent / budgetLimit) * 100
                  : 0

                return (
                  <div
                    className="budget-category-item"
                    key={budget.id}
                  >

                    <div className="budget-category-details">

                      <strong>{categoryName}</strong>

                      <span>
                        ${categorySpent.toFixed(2)} spent
                        {' / '}
                        ${budgetLimit.toFixed(2)} limit
                      </span>

                      <span>
                        ${categoryRemaining.toFixed(2)} remaining
                      </span>

                    </div>

                    <div className="budget-progress-track">
                      <div
                        className="budget-progress-fill"
                        style={{
                          width: `${Math.min(
                            categoryPercentage,
                            100
                          )}%`,
                        }}
                      />
                    </div>

                    <p className="budget-progress-caption">
                      {categoryPercentage.toFixed(0)}% used
                    </p>

                  </div>
                )
              })}

            </div>
          )}

        </div>

      </main>
    </div>
  )
}

export default BudgetPage
