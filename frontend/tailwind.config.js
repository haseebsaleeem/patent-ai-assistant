/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#14161A",
        surface: {
          DEFAULT: "#1C1F24",
          raised: "#22262D",
        },
        line: {
          DEFAULT: "#2A2E35",
          light: "#363B44",
        },
        ink: {
          DEFAULT: "#EDEEF0",
          muted: "#9098A3",
          faint: "#666D78",
        },
        accent: {
          DEFAULT: "#E0A84C",
          hover: "#EDB962",
          muted: "#4A3B22",
        },
        success: "#4FAE8C",
        warning: "#E0954C",
        danger: "#E2685A",
      },
      fontFamily: {
        display: ["Plus Jakarta Sans", "sans-serif"],
        sans: ["Plus Jakarta Sans", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      borderRadius: {
        card: "12px",
        pill: "999px",
        input: "8px",
      },
      boxShadow: {
        card: "0 1px 2px rgba(0,0,0,0.4), 0 0 0 1px rgba(255,255,255,0.03)",
      },
    },
  },
  plugins: [],
};