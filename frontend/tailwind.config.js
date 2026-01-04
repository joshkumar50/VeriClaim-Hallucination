/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        verified: '#10b981',
        partially: '#f59e0b',
        hallucinated: '#ef4444',
      },
    },
  },
  plugins: [],
}

