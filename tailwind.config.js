/** @type {import('tailwindcss').Config} */
const path = require("path");

module.exports = {
  content: [
    // Absolute paths for Vue/Vite build (root is app/static)
    path.join(__dirname, "app/static/index.html"),
    path.join(__dirname, "app/static/src/**/*.{vue,ts,tsx,js}"),
    // Keep old paths during migration
    path.join(__dirname, "app/static/**/*.{html,js}"),
    path.join(__dirname, "app/templates/**/*.html"),
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        // Brand colors matching CSS variables
        primary: {
          DEFAULT: "#2563eb",
          light: "#3b82f6",
          dark: "#1e40af",
        },
        secondary: {
          DEFAULT: "#14b8a6",
          light: "#2dd4bf",
          dark: "#0f766e",
        },
        accent: "#14b8a6",
        success: "#10b981",
        warning: "#f59e0b",
        danger: "#ef4444",
        info: "#0ea5e9",
      },
      boxShadow: {
        sm: "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
        md: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
        lg: "0 10px 15px -3px rgba(0, 0, 0, 0.1)",
      },
      animation: {
        "fade-in": "fadeIn 0.4s ease-out",
        bounce: "bounce-custom 1.4s infinite",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0", transform: "translateY(20px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "bounce-custom": {
          "0%, 100%": { transform: "translateY(0)", opacity: "1" },
          "50%": { transform: "translateY(-8px)" },
        },
      },
    },
  },
  plugins: [],
};
