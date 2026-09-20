import "./globals.css";
import Navigation from "@/components/Navigation";

export const metadata = {
  title: "Digital Footprint Intelligence — Neurax 3.0",
  description: "Privacy-First Evidence-Backed Multi-Platform Entity Correlation & Footprint Intelligence",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="flex min-h-screen bg-base text-text">
        <Navigation />
        <main className="flex-1 overflow-y-auto p-8 max-w-7xl mx-auto">
          {children}
        </main>
      </body>
    </html>
  );
}
