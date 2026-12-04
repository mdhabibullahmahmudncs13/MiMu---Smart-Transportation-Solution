/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: "#ff385c",
          active: "#e00b41",
          disabled: "#ffd1da",
        },
        luxe: "#460479",
        plus: "#92174d",
        canvas: "#ffffff",
        surface: {
          DEFAULT: "#ffffff",
          soft: "#f7f7f7",
          strong: "#f2f2f2",
        },
        hairline: {
          DEFAULT: "#dddddd",
          soft: "#ebebeb",
        },
        "border-strong": "#c1c1c1",
        ink: "#222222",
        body: "#3f3f3f",
        muted: {
          DEFAULT: "#6a6a6a",
          soft: "#929292",
        },
        "on-primary": "#ffffff",
        error: {
          DEFAULT: "#c13515",
          hover: "#b32505",
        },
        "legal-link": "#428bff",
        scrim: "rgba(0, 0, 0, 0.5)",
      },
      fontFamily: {
        sans: [
          '"Airbnb Cereal VF"',
          "Circular",
          "Inter",
          "-apple-system",
          "system-ui",
          "Roboto",
          '"Helvetica Neue"',
          "sans-serif",
        ],
      },
      borderRadius: {
        sm: "8px",
        md: "14px",
        xl: "32px",
        full: "9999px",
      },
      boxShadow: {
        "card-float":
          "rgba(0, 0, 0, 0.02) 0 0 0 1px, rgba(0, 0, 0, 0.04) 0 2px 6px 0, rgba(0, 0, 0, 0.1) 0 4px 8px 0",
      },
      spacing: {
        section: "64px",
      },
      screens: {
        tablet: "744px",
        desktop: "1128px",
        wide: "1440px",
      },
    },
  },
  plugins: [],
};
