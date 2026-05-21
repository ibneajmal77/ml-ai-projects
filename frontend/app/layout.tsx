import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Support Copilot",
  description: "AI-powered customer support ticket management",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="h-full">
      <body className="h-full bg-gray-50 text-gray-900 antialiased">
        <div className="flex flex-col h-full">
          {/* Top nav */}
          <header className="h-14 bg-white border-b flex items-center px-6 shrink-0 shadow-sm">
            <div className="flex items-center gap-2">
              <span className="text-xl">🎧</span>
              <span className="font-semibold text-gray-800 tracking-tight">Support Copilot</span>
            </div>
            <span className="ml-3 text-xs bg-blue-100 text-blue-700 px-2 py-0.5 rounded-full">
              AI-Powered
            </span>
          </header>
          <div className="flex-1 overflow-hidden">{children}</div>
        </div>
      </body>
    </html>
  );
}
