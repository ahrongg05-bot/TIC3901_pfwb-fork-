import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import './TransactionsPage.css'

function TransactionsPage() {
  const [transactions, setTransactions] = useState([])
  const [search, setSearch] = useState('')

  // Fetch transactions from backend
  useEffect(() => {
    fetch('http://127.0.0.1:8000/transactions/')
      .then((response) => response.json())
      .then((data) => {
        setTransactions(data)
      })
      .catch((error) => {
        console.error('Error fetching transactions:', error)
      })
  }, [])

  // Calculate total income
  const income = transactions
    .filter((transaction) => transaction.transaction_type === 'income')
    .reduce(
      (total, transaction) => total + Number(transaction.amount),
      0
    )

  // Calculate total expenses
  const expenses = transactions
    .filter((transaction) => transaction.transaction_type === 'expense')
    .reduce(
      (total, transaction) => total + Number(transaction.amount),
      0
    )

  // Calculate net balance
  const net = income - expenses

  // Search transactions by description
  const filteredTransactions = transactions.filter((transaction) =>
    transaction.description
      .toLowerCase()
      .includes(search.toLowerCase())
  )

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

          <Link
            className="active"
            to="/transactions"
          >
            Transactions
          </Link>

          <Link to="#">Budget</Link>
          <Link to="#">Forecast</Link>
          <Link to="#">Scenarios</Link>
        </nav>

        <Link
          className="logout"
          to="/"
        >
          Logout
        </Link>

      </aside>

      {/* Main content */}
      <main className="transactions-content">

        {/* Page header */}
        <div className="transactions-header">

          <div className="title-row">
            <h1>Transactions</h1>

            <div className="info-tooltip">
              <span className="info-icon">i</span>

              <span className="tooltip-text">
                Track and manage your income and expenses.
              </span>
            </div>
          </div>

          <button
            className="add-transaction-button"
            type="button"
          >
            + Add Transaction
          </button>

        </div>

        {/* Summary cards */}
        <div className="summary-cards">

          <div className="summary-card income-card">
            <h3>Income</h3>
            <p>${income.toFixed(2)}</p>
          </div>

          <div className="summary-card expense-card">
            <h3>Expenses</h3>
            <p>${expenses.toFixed(2)}</p>
          </div>

          <div className="summary-card net-card">
            <h3>Net</h3>
            <p className={net >= 0 ? 'positive-net' : 'negative-net'}>
                ${net.toFixed(2)}
            </p>
          </div>

        </div>

        {/* Transactions table card */}
        <div className="transactions-table-container">

          {/* Filters */}
          <div className="filters">

            <input
              type="text"
              placeholder="Search Description..."
              value={search}
              onChange={(event) =>
                setSearch(event.target.value)
              }
            />

            <select defaultValue="all">
              <option value="all">
                All Categories
              </option>
            </select>

            <select defaultValue="month">
              <option value="month">
                This Month
              </option>
            </select>

          </div>

          {/* Table */}
          <table className="transactions-table">

            <thead>
              <tr>
                <th>Date</th>
                <th>Description</th>
                <th>Category</th>
                <th>Type</th>
                <th>Amount</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>

              {filteredTransactions.map((transaction) => (

                <tr key={transaction.id}>

                  <td>
                    {new Date(
                      transaction.transaction_date
                    ).toLocaleDateString()}
                  </td>

                  <td>
                    {transaction.description}
                  </td>

                  <td>
                    {transaction.category_id}
                  </td>

                  <td>
                    <span
                      className={`type-badge ${transaction.transaction_type}`}
                    >
                      {transaction.transaction_type}
                    </span>
                  </td>

                  <td
                    className={
                      transaction.transaction_type === 'income'
                        ? 'income-amount'
                        : 'expense-amount'
                    }
                  >
                    {transaction.transaction_type === 'income'
                      ? '+'
                      : '-'}
                    ${Number(transaction.amount).toFixed(2)}
                  </td>

                  <td>
                    <div className="action-buttons">

                      <button
                        className="edit-button"
                        type="button"
                      >
                        Edit
                      </button>

                      <button
                        className="delete-button"
                        type="button"
                      >
                        Delete
                      </button>

                    </div>
                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

      </main>

    </div>
  )
}

export default TransactionsPage