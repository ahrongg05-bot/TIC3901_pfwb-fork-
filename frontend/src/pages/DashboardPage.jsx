
import { Link } from 'react-router-dom'
import './TransactionsPage.css'

function DashboardPage() {
  return (
    <div className="transactions-page">

      {/* Sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">$</div>
          <span>iSave</span>
        </div>

        <nav>
          <Link className="active" to="/dashboard">
            Dashboard
          </Link>
          <Link to="/transactions">Transactions</Link>
          <Link to="#">Budget</Link>
          <Link to="#">Forecast</Link>
          <Link to="#">Scenarios</Link>
        </nav>

        <Link className="logout" to="/">
          Logout
        </Link>
      </aside>

      {/* Main content */}
      <main className="transactions-content">
        <div className="transactions-header">
          <h1>Dashboard</h1>
        </div>

        <p>Welcome to your iSave financial dashboard.</p>
      </main>

    </div>
  )
}

export default DashboardPage
