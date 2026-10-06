import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import './TransactionsPage.css'

function TransactionsPage() {
  const [transactions, setTransactions] = useState([])
  const [categories, setCategories] = useState([])
  const [search, setSearch] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('all')

  const [currentPage, setCurrentPage] = useState(1)
  const transactionsPerPage = 10

  const [dateFilter, setDateFilter] = useState('this-month')
  const [selectedMonth, setSelectedMonth] = useState(
    new Date().getMonth()
  )
  const [selectedYear, setSelectedYear] = useState(
    new Date().getFullYear()
  )

  const [showAddModal, setShowAddModal] = useState(false)
  const [showEditModal, setShowEditModal] = useState(false)
  const [editingTransaction, setEditingTransaction] = useState(null)

  const [newTransaction, setNewTransaction] = useState({
    transaction_date: '',
    description: '',
    category_id: '',
    transaction_type: 'expense',
    amount: '',
  })

  // Fetch transactions from backend
  useEffect(() => {
    fetch('http://127.0.0.1:8000/transactions/')
      .then((response) => response.json())
      .then((data) => {
        const sortedTransactions = [...data].sort(
          (a, b) =>
            new Date(b.transaction_date) -
            new Date(a.transaction_date)
        )
        setTransactions(sortedTransactions)
      })
      .catch((error) => {
        console.error('Error fetching transactions:', error)
      })
  }, [])

  // Fetch categories from backend
  useEffect(() => {
  fetch('http://127.0.0.1:8000/categories/')
    .then((response) => response.json())
    .then((data) => {
      setCategories(data)
    })
    .catch((error) => {
      console.error('Error fetching categories:', error)
    })
}, [])

  const handleAddTransaction = async () => {
  const transactionData = {
    category_id: Number(newTransaction.category_id),
    transaction_date: newTransaction.transaction_date,
    description: newTransaction.description,
    amount: Number(newTransaction.amount),
    transaction_type: newTransaction.transaction_type,
    user_id: 2,
  }

  try {
    const response = await fetch(
      'http://127.0.0.1:8000/transactions/',
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(transactionData),
      }
    )

    if (!response.ok) {
      throw new Error('Failed to add transaction')
    }

    const createdTransaction = await response.json()

    setTransactions((currentTransactions) =>
      [...currentTransactions, createdTransaction].sort(
        (a, b) =>
          new Date(b.transaction_date) -
          new Date(a.transaction_date)
      )
    )

    setNewTransaction({
      transaction_date: '',
      description: '',
      category_id: '',
      transaction_type: 'expense',
      amount: '',
    })

    setShowAddModal(false)
  } catch (error) {
    console.error('Error adding transaction:', error)
  }
}

  // Calculate total income
  const income = transactions
    .filter((transaction) => transaction.transaction_type === 'income')
    .reduce(
      (total, transaction) => total + Number(transaction.amount),
      0
    )
  
  // For delete 
  const handleDeleteTransaction = async (transactionId) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this transaction?'
    )

    if (!confirmed) {
      return
    }

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/transactions/${transactionId}`,
        {
          method: 'DELETE',
        }
      )

      if (!response.ok) {
        throw new Error('Failed to delete transaction')
      }

      setTransactions(
        transactions.filter(
          (transaction) => transaction.id !== transactionId
        )
      )
    } catch (error) {
      console.error('Error deleting transaction:', error)
    }
  }

  // Open edit transaction modal
  const handleEditClick = (transaction) => {
    setEditingTransaction({
      ...transaction,
      transaction_date:
        transaction.transaction_date.split('T')[0],
    })

    setShowEditModal(true)
  }

  // Update edited transaction
  const handleUpdateTransaction = async () => {
    const transactionData = {
      category_id: Number(editingTransaction.category_id),
      transaction_date: editingTransaction.transaction_date,
      description: editingTransaction.description,
      amount: Number(editingTransaction.amount),
      transaction_type: editingTransaction.transaction_type,
      user_id: editingTransaction.user_id,
    }

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/transactions/${editingTransaction.id}`,
        {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(transactionData),
        }
      )

      if (!response.ok) {
        throw new Error('Failed to update transaction')
      }

      const updatedTransaction = await response.json()

      setTransactions(
        transactions.map((transaction) =>
          transaction.id === updatedTransaction.id
            ? updatedTransaction
            : transaction
        )
      )

      setShowEditModal(false)
      setEditingTransaction(null)

    } catch (error) {
      console.error('Error updating transaction:', error)
    }
  }
  
  // Calculate total expenses
  const expenses = transactions
    .filter((transaction) => transaction.transaction_type === 'expense')
    .reduce(
      (total, transaction) => total + Number(transaction.amount),
      0
    )

  // Calculate net balance
  const net = income - expenses

  // Filter transactions by description, category and date
  const filteredTransactions = transactions.filter((transaction) => {
  // Search filter
  const matchesSearch = transaction.description
    .toLowerCase()
    .includes(search.toLowerCase())

  // Category filter
  const matchesCategory =
    categoryFilter === 'all' ||
    transaction.category_id === Number(categoryFilter)

  // Date filter
  const transactionDate = new Date(transaction.transaction_date)

  const transactionMonth = transactionDate.getMonth()
  const transactionYear = transactionDate.getFullYear()

  const today = new Date()

  const currentMonth = today.getMonth()
  const currentYear = today.getFullYear()

  let matchesDate = true

  // This Month
  if (dateFilter === 'this-month') {
    matchesDate =
      transactionMonth === currentMonth &&
      transactionYear === currentYear
  }

  // Last Month
  else if (dateFilter === 'last-month') {
    const lastMonthDate = new Date(
      currentYear,
      currentMonth - 1,
      1
    )

    matchesDate =
      transactionMonth === lastMonthDate.getMonth() &&
      transactionYear === lastMonthDate.getFullYear()
  }

  // Custom Month + Year
  else if (dateFilter === 'custom') {
    matchesDate =
      transactionMonth === Number(selectedMonth) &&
      transactionYear === Number(selectedYear)
  }

  // All Time
  else if (dateFilter === 'all-time') {
    matchesDate = true
  }

  return matchesSearch && matchesCategory && matchesDate
})

  // Pagination
  const totalPages = Math.ceil(
    filteredTransactions.length / transactionsPerPage
  )
  const startIndex =
    (currentPage - 1) * transactionsPerPage

  const endIndex =
    startIndex + transactionsPerPage

  const paginatedTransactions =
    filteredTransactions.slice(startIndex, endIndex)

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
            onClick={() => setShowAddModal(true)}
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

            <select
              value={categoryFilter}
              onChange={(event) =>
                setCategoryFilter(event.target.value)
              }
            >
              <option value="all">
                All Categories
              </option>

              {categories.map((category) => (
                <option
                  key={category.id}
                  value={category.id}
                >
                  {category.name}
                </option>
              ))}
            </select>

            <select 
              value={dateFilter}
              onChange={(event) =>
                setDateFilter(event.target.value)
              }
            >
              <option value="this-month">
                This Month
              </option>

              <option value="last-month">
                Last Month
              </option>

              <option value="all-time">
                All Time
              </option>

              <option value="custom">
                Choose Month...
              </option>
            </select>

            {dateFilter === 'custom' && (
              <>
                <select
                  value={selectedMonth}
                  onChange={(event) =>
                    setSelectedMonth(event.target.value)
                  }
                >
                  <option value="0">January</option>
                  <option value="1">February</option>
                  <option value="2">March</option>
                  <option value="3">April</option>
                  <option value="4">May</option>
                  <option value="5">June</option>
                  <option value="6">July</option>
                  <option value="7">August</option>
                  <option value="8">September</option>
                  <option value="9">October</option>
                  <option value="10">November</option>
                  <option value="11">December</option>
                </select>

                <select
                  value={selectedYear}
                  onChange={(event) =>
                    setSelectedYear(event.target.value)
                  }
                >
                  <option value="2024">2024</option>
                  <option value="2025">2025</option>
                  <option value="2026">2026</option>
                  <option value="2027">2027</option>
                  <option value="2028">2028</option>
                </select>
              </>
            )}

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

              {paginatedTransactions.map((transaction) => (

                <tr key={transaction.id}>

                  <td>
                    {new Date(
                      transaction.transaction_date
                    ).toLocaleDateString('en-GB')}
                  </td>

                  <td>
                    {transaction.description}
                  </td>

                  <td>
                    {categories.find(
                      (category) => category.id === transaction.category_id
                    )?.name || transaction.category_id}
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
                        onClick={() =>
                          handleEditClick(transaction)
                        }
                      >
                        Edit
                      </button>

                      <button
                        className="delete-button"
                        type="button"
                        onClick={() =>
                          handleDeleteTransaction(transaction.id)
                        }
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
      
      {/* Add Transaction Modal */}
      {showAddModal && (
        <div className="modal-overlay">

          <div className="transaction-modal">

            <div className="modal-header">
              <h2>Add Transaction</h2>

              <button
                className="modal-close-button"
                type="button"
                onClick={() => setShowAddModal(false)}
              >
                ×
              </button>
            </div>

            <div className="transaction-form">

              <label>
                Date
                <input 
                  type="date"
                  value={newTransaction.transaction_date}
                  onChange={(event) =>
                    setNewTransaction({
                      ...newTransaction,
                      transaction_date: event.target.value,
                    })
                  }
                />
              </label>

              <label>
                Description
                <input
                  type="text"
                  placeholder="e.g. Lunch"
                  value={newTransaction.description}
                  onChange={(event) =>
                    setNewTransaction({
                      ...newTransaction,
                      description: event.target.value,
                    })
                  }
                />
              </label>

              <label>
                Category
                <select 
                  value={newTransaction.category_id}
                  onChange={(event) =>
                    setNewTransaction({
                      ...newTransaction,
                      category_id: event.target.value,
                    })
                  }
                >
                  <option value="" disabled>
                    Select category
                  </option>

                  {categories.map((category) => (
                    <option
                      key={category.id}
                      value={category.id}
                    >
                      {category.name}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Type
                <select 
                  value={newTransaction.transaction_type}
                  onChange={(event) =>
                    setNewTransaction({
                      ...newTransaction,
                      transaction_type: event.target.value,
                    })
                  }
                >
                  <option value="income">Income</option>
                  <option value="expense">Expense</option>
                </select>
              </label>

              <label>
                Amount
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  placeholder="0.00"
                  value={newTransaction.amount}
                  onChange={(event) =>
                    setNewTransaction({
                      ...newTransaction,
                      amount: event.target.value,
                    })
                  }
                />
              </label>

            </div>

            <div className="modal-actions">

              <button
                className="cancel-button"
                type="button"
                onClick={() => setShowAddModal(false)}
              >
                Cancel
              </button>

              <button
                className="save-transaction-button"
                type="button"
                onClick={handleAddTransaction}
              >
                Add Transaction
              </button>

            </div>

          </div>

        </div>
      )}

      {/* Edit Transaction Modal */}
      {showEditModal && editingTransaction && (
        <div className="modal-overlay">
          <div className="transaction-modal">
            <div className="modal-header">

              <h2>Edit Transaction</h2>

              <button
                className="modal-close-button"
                type="button"
                onClick={() => {
                  setShowEditModal(false)
                  setEditingTransaction(null)
                }}
              >
                ×
              </button>

            </div>


            <div className="transaction-form">

              <label>
                Date
                <input
                  type="date"
                  value={editingTransaction.transaction_date}
                  onChange={(event) =>
                    setEditingTransaction({
                      ...editingTransaction,
                      transaction_date: event.target.value,
                    })
                  }
                />
              </label>


              <label>
                Description
                <input
                  type="text"
                  value={editingTransaction.description}
                  onChange={(event) =>
                    setEditingTransaction({
                      ...editingTransaction,
                      description: event.target.value,
                    })
                  }
                />
              </label>


              <label>
                Category
                <select
                  value={editingTransaction.category_id}
                  onChange={(event) =>
                    setEditingTransaction({
                      ...editingTransaction,
                      category_id: event.target.value,
                    })
                  }
                >

                  {categories.map((category) => (
                    <option
                      key={category.id}
                      value={category.id}
                    >
                      {category.name}
                    </option>
                  ))}

                </select>
              </label>


              <label>
                Type
                <select
                  value={editingTransaction.transaction_type}
                  onChange={(event) =>
                    setEditingTransaction({
                      ...editingTransaction,
                      transaction_type: event.target.value,
                    })
                  }
                >

                  <option value="income">
                    Income
                  </option>

                  <option value="expense">
                    Expense
                  </option>

                </select>
              </label>


              <label>
                Amount
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  value={editingTransaction.amount}
                  onChange={(event) =>
                    setEditingTransaction({
                      ...editingTransaction,
                      amount: event.target.value,
                    })
                  }
                />
              </label>

            </div>


            <div className="modal-actions">

              <button
                className="cancel-button"
                type="button"
                onClick={() => {
                  setShowEditModal(false)
                  setEditingTransaction(null)
                }}
              >
                Cancel
              </button>


              <button
                className="save-transaction-button"
                type="button"
                onClick={handleUpdateTransaction}
              >
                Save Changes
              </button>

            </div>

          </div>

        </div>
      )}

    </div>
  )
}

export default TransactionsPage