import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "TheJust Note",
  description: "Record, organise and study your church sermons.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
