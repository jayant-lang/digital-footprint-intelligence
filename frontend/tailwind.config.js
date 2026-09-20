/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        base: "#F7F7F5",
        surface: "#FFFFFF",
        border: "#E5E5E3",
        text: "#171717",
        secondary: "#737373",
        support: "#A3A3A3",
        accent: "#0F0F0F",
        warning: "#D97706",
        danger: "#DC2626",
        success: "#16A34A",
      },
      borderRadius: {
        sm: "8px",
        md: "12px",
        lg: "16px",
      },
    },
  },
  plugins: [],
};
