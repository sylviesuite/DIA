import { useState } from 'react'
import { generateMockChecks } from './lib/mockGenerator'
import { createDiff } from './lib/diff'
import 'diff2html/bundles/css/diff2html.min.css'

const EXAMPLE_CODE = `def calculate_discount(price, discount_percent):
    """Calculate discounted price."""
    return price * (1 - discount_percent / 100)
`

function App() {
  const [code, setCode] = useState(EXAMPLE_CODE)
  const [functionName, setFunctionName] = useState('calculate_discount')
  const [diff, setDiff] = useState('')
  const [modifiedCode, setModifiedCode] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  const handleGenerate = () => {
    setIsLoading(true)
    
    // Simulate API delay
    setTimeout(() => {
      const checks = generateMockChecks(functionName, code)
      const modified = insertChecks(code, functionName, checks)
      const diffHtml = createDiff(code, modified, 'file.py')
      
      setModifiedCode(modified)
      setDiff(diffHtml)
      setIsLoading(false)
    }, 500)
  }

  const handleDownload = () => {
    const blob = new Blob([modifiedCode], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'modified_code.py'
    a.click()
    URL.revokeObjectURL(url)
  }

  const handleCopyPatch = () => {
    navigator.clipboard.writeText(modifiedCode)
    alert('Modified code copied to clipboard!')
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-bold text-gray-900">
            DIA - Defensive Instrumentation Assistant
          </h1>
          <p className="mt-2 text-sm text-gray-600">
            Try DIA in your browser - paste Python code and see defensive checks generated
          </p>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        <div className="space-y-6">
          {/* Input Section */}
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-xl font-semibold mb-4">Input</h2>
            
            <div className="space-y-4">
              <div>
                <label htmlFor="code" className="block text-sm font-medium text-gray-700 mb-2">
                  Python Code
                </label>
                <textarea
                  id="code"
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  className="w-full h-64 px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-mono text-sm"
                  placeholder="Paste your Python code here..."
                />
              </div>

              <div>
                <label htmlFor="function" className="block text-sm font-medium text-gray-700 mb-2">
                  Function Name
                </label>
                <input
                  id="function"
                  type="text"
                  value={functionName}
                  onChange={(e) => setFunctionName(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="function_name or ClassName.method_name"
                />
              </div>

              <button
                onClick={handleGenerate}
                disabled={isLoading || !code || !functionName}
                className="w-full bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                {isLoading ? 'Generating...' : 'Generate Checks'}
              </button>
            </div>
          </div>

          {/* Diff Section */}
          {diff && (
            <div className="bg-white shadow rounded-lg p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-semibold">Changes</h2>
                <div className="space-x-2">
                  <button
                    onClick={handleCopyPatch}
                    className="px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2 transition-colors"
                  >
                    Copy Code
                  </button>
                  <button
                    onClick={handleDownload}
                    className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 transition-colors"
                  >
                    Download File
                  </button>
                </div>
              </div>
              
              <div 
                className="border border-gray-200 rounded-md overflow-auto"
                dangerouslySetInnerHTML={{ __html: diff }}
              />
            </div>
          )}

          {/* Info Section */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-blue-900 mb-2">
              ℹ️ Demo Mode
            </h3>
            <p className="text-blue-800 text-sm">
              This is a browser-based demo using a mock generator. The actual CLI uses Claude AI to generate 
              context-aware defensive checks. Install the CLI to get real LLM-powered instrumentation.
            </p>
          </div>
        </div>
      </main>

      <footer className="mt-12 bg-white border-t border-gray-200">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8 text-center text-sm text-gray-600">
          <p>
            DIA - Defensive Instrumentation Assistant | 
            <a href="https://github.com/sylviesuite/dia" className="text-blue-600 hover:text-blue-800 ml-1">
              GitHub
            </a>
          </p>
        </div>
      </footer>
    </div>
  )
}

// Simple insertion logic for demo
function insertChecks(code: string, funcName: string, checks: string[]): string {
  const lines = code.split('\n')
  const result: string[] = []
  let inFunction = false
  let insertedPre = false
  
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i]
    
    // Detect function start
    if (line.includes(`def ${funcName}(`)) {
      inFunction = true
      result.push(line)
      continue
    }
    
    // Insert after docstring or at first line of function
    if (inFunction && !insertedPre) {
      const trimmed = line.trim()
      
      // Skip docstring
      if (trimmed.startsWith('"""') || trimmed.startsWith("'''")) {
        result.push(line)
        continue
      }
      
      // Insert checks
      result.push(`    # DIA-BEGIN:${funcName}`)
      checks.forEach(check => {
        result.push(`    ${check}`)
      })
      result.push(`    # DIA-END:${funcName}`)
      insertedPre = true
    }
    
    result.push(line)
  }
  
  return result.join('\n')
}

export default App
