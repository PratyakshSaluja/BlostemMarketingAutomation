/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#0a0a0a',
        panel: '#ffffff',
        paper: '#ffffff',
        edge: '#e5e5e5',
        accent: '#0a0a0a',
        accentDim: '#525252',
        warn: '#525252',
        danger: '#171717',
        muted: '#737373',
      },
      fontFamily: {
        mono: ['ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },
    },
  },
  plugins: [],
};
