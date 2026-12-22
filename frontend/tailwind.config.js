/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        app: {
          bg: '#F6F8FC',
          surface: '#FFFFFF',
          text: '#172033',
          muted: '#758197',
          blue: '#356DF3',
          blueLight: '#5A8CFF',
          success: '#16A477',
          warning: '#E9A23B',
          danger: '#E45B64',
          border: '#E7EBF2',
          darkBg: '#101522',
          darkSurface: '#171F30',
          darkSecondary: '#202B40',
          darkBorder: '#2A364F',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'Consolas', 'monospace'],
      },
    },
  },
  plugins: [],
};
