/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./404.html", "./assets/app.js"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#07090c",
          900: "#0a0d11",
          850: "#0e1217",
          800: "#111417",
          750: "#161a1f",
          700: "#1d2023",
          650: "#242930"
        },
        line: {
          DEFAULT: "#2a3239",
          soft: "#1d262b"
        },
        phosphor: {
          DEFAULT: "#00ff9c",
          dim: "#00e38a",
          deep: "#00a866"
        },
        signal: "#5de6ff",
        amber: "#ffba4b",
        alert: "#ff5c72",
        fog: {
          DEFAULT: "#e6f2ec",
          muted: "#9ab0a4",
          faint: "#6f8579"
        }
      },
      fontFamily: {
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"]
      },
      maxWidth: {
        shell: "1200px"
      },
      letterSpacing: {
        caps: "0.09em"
      },
      boxShadow: {
        phosphor: "0 0 0 1px rgba(0, 255, 156, 0.35), 0 0 28px -8px rgba(0, 255, 156, 0.45)"
      }
    }
  },
  plugins: []
};
