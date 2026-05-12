/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: '#6BB8D4',
        dark: '#1E2235',
        mid: '#3D4F6E',
        light: '#E8EAED',
        'off-white': '#F5F6F8',
        accent: '#A8D8EA',
        secondary: '#FF6B6B',
        success: '#6BCB77',
      },
      fontFamily: {
        sans: ['"Noto Sans KR"', 'sans-serif'],
      },
    },
  },
  plugins: [],
}

