import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        bg: "#000000",
        surface: "#111111",
        "surface-2": "#1c1c1c",
        border: "#2a2a2a",
        muted: "#737373",
        green: "#22c55e",
        red: "#ef4444",
        accent: "#ffffff",
        warning: "#eab308",
        forecast: "#a78bfa",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
      },
    },
  },
  plugins: [],
};

export default config;
