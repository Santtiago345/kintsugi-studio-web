export interface NavItem {
  href: string;
  label: string;
}

export const NAV_ITEMS: NavItem[] = [
  { href: "/", label: "Inicio" },
  { href: "/servicios", label: "Servicios" },
  { href: "/filosofia", label: "Filosofía" },
  { href: "/galeria", label: "Galería" },
  { href: "/contacto", label: "Contacto" },
];
