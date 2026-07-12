/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        void: '#0A0D12',
        panel: '#10141B',
        'panel-raised': '#171C25',
        'panel-hover': '#1C222D',
        line: '#232936',
        'line-bright': '#323A49',
        'text-primary': '#E7EAF0',
        'text-secondary': '#A7B0BF',
        'text-muted': '#6E7887',
        cyan: {
          DEFAULT: '#35D0C0',
          dim: '#1F7A70',
          glow: 'rgba(53, 208, 192, 0.18)',
        },
        emerald: {
          DEFAULT: '#34D399',
          dim: '#1C7D5B',
          glow: 'rgba(52, 211, 153, 0.18)',
        },
        violet: {
          DEFAULT: '#9C8FFF',
          dim: '#5B4FC7',
          glow: 'rgba(156, 143, 255, 0.18)',
        },
        amber: {
          DEFAULT: '#F5A623',
          dim: '#8A5D14',
          glow: 'rgba(245, 166, 35, 0.18)',
        },
        red: {
          DEFAULT: '#FF4D5E',
          dim: '#8F2530',
          glow: 'rgba(255, 77, 94, 0.18)',
        },
      },
      fontFamily: {
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
        sans: ['"IBM Plex Sans"', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      fontSize: {
        '2xs': ['0.6875rem', { lineHeight: '1rem', letterSpacing: '0.02em' }],
      },
      boxShadow: {
        panel: '0 0 0 1px rgba(35,41,54,0.8), 0 8px 24px -8px rgba(0,0,0,0.5)',
      },
      keyframes: {
        pulseDot: {
          '0%, 100%': { opacity: '1', transform: 'scale(1)' },
          '50%': { opacity: '0.4', transform: 'scale(0.85)' },
        },
        flowPulse: {
          '0%': { transform: 'translateX(-100%)', opacity: '0' },
          '15%': { opacity: '1' },
          '85%': { opacity: '1' },
          '100%': { transform: 'translateX(100%)', opacity: '0' },
        },
        slideIn: {
          '0%': { transform: 'translateY(-6px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        toastIn: {
          '0%': { transform: 'translateX(110%)', opacity: '0' },
          '100%': { transform: 'translateX(0)', opacity: '1' },
        },
      },
      animation: {
        'pulse-dot': 'pulseDot 1.6s ease-in-out infinite',
        'flow-pulse': 'flowPulse 1.8s ease-in-out infinite',
        'slide-in': 'slideIn 0.2s ease-out',
        'toast-in': 'toastIn 0.25s cubic-bezier(0.16, 1, 0.3, 1)',
      },
    },
  },
  plugins: [],
}
