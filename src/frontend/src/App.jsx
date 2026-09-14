import { useState } from 'react'
import InvestigationRequestForm from './components/InvestigationRequestForm'
import DossieWorkspace from './components/DossieWorkspace'
import './App.css'

function App() {
  const [activeTab, setActiveTab] = useState('request')

  return (
    <main>
      <nav className="app-tabs">
        <button
          type="button"
          className={activeTab === 'request' ? 'app-tab active' : 'app-tab'}
          onClick={() => setActiveTab('request')}
        >
          Solicitar investigação
        </button>
        <button
          type="button"
          className={activeTab === 'dossie' ? 'app-tab active' : 'app-tab'}
          onClick={() => setActiveTab('dossie')}
        >
          Dossiê
        </button>
      </nav>

      {activeTab === 'request' ? <InvestigationRequestForm /> : <DossieWorkspace />}
    </main>
  )
}

export default App

