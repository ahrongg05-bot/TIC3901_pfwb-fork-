import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import './TransactionsPage.css'

function ForecastPage() {
  const [forecast, setForecast] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch('http://127.0.0.1:8000/forecast/')
      .then((response) => {
        if (!response.ok) {
          throw new Error('Unable to load the spending forecast.')
        }
        return response.json()
      })
      .then((data) => {
        setForecast(data)
        setLoading(false)
      })
      .catch((err) => {
        setError(err.message)
        setLoading(false)
      })
  }, [])

  const formatMoney = (amount) =>
    new Intl.NumberFormat('en-SG', {
      style: 'currency',
      currency: 'SGD',
    }).format(amount)

  return (
    <div className="transactions-page">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">$</div>
          <span>iSave</span>
        </div>

        <nav>
          <Link to="#">Dashboard</Link>
          <Link to="/transactions">Transactions</Link>
          <Link to="#">Budget</Link>
          <Link className="active" to="/forecast">Forecast</Link>
          <Link to="#">Scenarios</Link>
        </nav>

        <Link className="logout" to="/">Logout</Link>
      </aside>

      <main className="transactions-content">
        <div className="transactions-header">
          <h1>Spending Forecast</h1>
          <p>Understand your spending trends and estimate future expenses.</p>
        </div>

        {loading && <p>Loading your forecast...</p>}

        {error && (
          <p role="alert">
            {error} Please check that the backend server is running.
          </p>
        )}

        {forecast && (
          <>
            <section>
              <p>
                Demo forecast using synthetic data — not your actual
                personal transactions.
              </p>

              <h2>Predicted Spending: {forecast.forecast_month}</h2>
              <h1>{formatMoney(forecast.predicted_spending)}</h1>
              <p>
                Model evaluation MAE: {formatMoney(forecast.mae)}
              </p>
            </section>

            <section>
              <h2>Monthly Spending History</h2>
              <p>Historical monthly expenses from the demo dataset.</p>
              <br />
              <div style={{ width: '100%', height: 320 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart
                    data={forecast.history}
                    margin={{
                      top: 10,
                      right: 20,
                      left: 20,
                      bottom: 10,
                    }}
                  >
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" />
                    <YAxis
                      tickFormatter={(value) =>
                        `$${value.toLocaleString()}`
                      }
                    />
                    <Tooltip
                      formatter={(value) => formatMoney(value)}
                    />
                    <Line
                      type="monotone"
                      dataKey="amount"
                      name="Monthly spending"
                      stroke="#2563eb"
                      strokeWidth={3}
                      dot={{ r: 4 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </section>
          </>
        )}
      </main>
    </div>
  )
}

export default ForecastPage