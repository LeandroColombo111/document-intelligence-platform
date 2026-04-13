import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#171717",
        line: "#d6d3d1",
        paper: "#fafafa",
        mint: "#0f8f72",
        danger: "#c2410c"
      }
    }
  },
  plugins: []
};

export default config;
