import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'Minera Los Caballos - Sistema de Control de Inventario',
  description: 'Sistema de Gestión de Almacén, Vales de Entrega y Costeo PMP Contable',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="es" className="dark">
      <body className="bg-slate-950 text-slate-100 antialiased selection:bg-amber-500 selection:text-slate-950">
        {children}
      </body>
    </html>
  );
}
