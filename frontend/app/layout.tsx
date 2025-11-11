import "./globals.css";

export const metadata = { title: "Motu" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="site-header">
          <nav className="nav">
            <a href="/add">Add</a>
            <a href="/learn">Learn</a>
          </nav>
        </header>
        <main className="container">{children}</main>
      </body>
    </html>
  );
}