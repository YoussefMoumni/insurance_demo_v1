export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        bg: '#f4f7fb',
        surface: '#ffffff',
        'surface-alt': '#eef3f9',
        ink: '#16324a',
        muted: '#587086',
        line: '#d6e1ec',
        primary: '#1f5f8b',
        accent: '#2ea3b0',
        warm: '#d98c2b',
        success: '#2f7d5c',
        danger: '#b04f3d',
      },
      boxShadow: {
        panel: '0 18px 50px rgba(22, 50, 74, 0.10)',
      },
      borderRadius: {
        lg: '22px',
        md: '14px',
        sm: '10px',
      },
    },
  },
  plugins: [],
}
