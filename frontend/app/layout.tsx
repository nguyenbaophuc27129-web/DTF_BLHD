import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import PanicProvider from '@/components/panic/PanicProvider'
import './globals.css'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'THPT Dương Văn Thì',
  description: 'Website trường THPT Dương Văn Thì',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="vi">
      <body className={inter.className}>
        <PanicProvider>{children}</PanicProvider>
      </body>
    </html>
  )
}
