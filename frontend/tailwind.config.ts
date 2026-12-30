/** @type {import('tailwindcss').Config} */
const config = {
  darkMode: "class",
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        olive: {
          50: "#f5f7f0",
          100: "#e8ede0",
          200: "#d2dcc3",
          300: "#b3c59b",
          400: "#91aa72",
          500: "#6f8d4e",
          600: "#556f3a",
          700: "#42562e",
          800: "#364627",
          900: "#2e3b23",
          950: "#171f10",
        },
        gold: {
          400: "#e5c158",
          500: "#d4af37",
          600: "#b89020",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
    },
  },
  plugins: [],
};
export default config;
