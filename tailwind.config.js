/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                primary: "#1e293b",
                secondary: "#64748b",
                accent: "#3b82f6",
                success: "#059669",
                forest: "#064e3b"
            }
        },
    },
    plugins: [],
}
