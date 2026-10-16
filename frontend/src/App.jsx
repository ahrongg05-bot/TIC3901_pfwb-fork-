
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import LoginPage from './pages/LoginPage'
import SignupPage from './pages/SignupPage'
import TransactionsPage from './pages/TransactionsPage'
import BudgetPage from './pages/BudgetPage'
<<<<<<< HEAD
import DashboardPage from './pages/DashboardPage'
=======
import ForecastPage from './pages/ForecastPage'
>>>>>>> dev

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LoginPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/signup" element={<SignupPage />} />
        <Route path="/transactions" element={<TransactionsPage />} />
        <Route path="/budget" element={<BudgetPage />} />
<<<<<<< HEAD
        <Route path="/dashboard" element={<DashboardPage />} />
=======
        <Route path="/forecast" element={<ForecastPage />} />
>>>>>>> dev
      </Routes>
    </BrowserRouter>
  )
}

export default App