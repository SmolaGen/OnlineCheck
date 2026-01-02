import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './index.css'
import { init } from '@telegram-apps/sdk-react'
import { ErrorBoundary } from './components/ErrorBoundary'

// Initialize Telegram SDK v2
try {
    init();
} catch (e) {
    console.error('Failed to initialize Telegram SDK:', e);
}

ReactDOM.createRoot(document.getElementById('root')!).render(
    <React.StrictMode>
        <ErrorBoundary>
            <App />
        </ErrorBoundary>
    </React.StrictMode>,
)
