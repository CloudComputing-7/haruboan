interface IconProps {
  size?: number
  className?: string
}

function IconBase({ size = 56, gradient, children }: {
  size: number
  gradient: { id: string; from: string; mid?: string; to: string }
  children: React.ReactNode
}) {
  return (
    <svg width={size} height={size} viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id={gradient.id} x1="0" y1="0" x2="56" y2="56" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor={gradient.from} />
          {gradient.mid && <stop offset="50%" stopColor={gradient.mid} />}
          <stop offset="100%" stopColor={gradient.to} />
        </linearGradient>
        <filter id={`shadow-${gradient.id}`}>
          <feDropShadow dx="0" dy="4" stdDeviation="6" floodColor={gradient.to} floodOpacity="0.35" />
        </filter>
      </defs>
      {/* 배경 */}
      <rect width="56" height="56" rx="16" fill={`url(#${gradient.id})`} filter={`url(#shadow-${gradient.id})`} />
      {/* 상단 하이라이트 */}
      <rect width="56" height="28" rx="16" fill="white" fillOpacity="0.12" />
      {children}
    </svg>
  )
}

export function IconNewsfeed({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-news', from: '#60A5FA', to: '#7C3AED' }}>
      <rect x="14" y="18" width="28" height="3" rx="1.5" fill="white" />
      <rect x="14" y="24" width="22" height="3" rx="1.5" fill="white" fillOpacity="0.8" />
      <rect x="14" y="30" width="25" height="3" rx="1.5" fill="white" fillOpacity="0.8" />
      <rect x="14" y="36" width="18" height="3" rx="1.5" fill="white" fillOpacity="0.6" />
    </IconBase>
  )
}

export function IconCode({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-code', from: '#F59E0B', to: '#EF4444' }}>
      <path d="M22 22 L15 28 L22 34" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M34 22 L41 28 L34 34" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M30 18 L26 38" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeOpacity="0.8" />
    </IconBase>
  )
}

export function IconAlert({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-alert', from: '#F87171', to: '#DC2626' }}>
      <path d="M28 16 L42 40 H14 Z" stroke="white" strokeWidth="2" fill="none" strokeLinejoin="round" />
      <rect x="27" y="25" width="2" height="8" rx="1" fill="white" />
      <circle cx="28" cy="36.5" r="1.5" fill="white" />
    </IconBase>
  )
}

export function IconShieldQ({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-shieldq', from: '#A78BFA', to: '#5B21B6' }}>
      <path d="M28 14 L42 20 V30 C42 37 35 43 28 46 C21 43 14 37 14 30 V20 Z" stroke="white" strokeWidth="2" fill="none" />
      <text x="28" y="34" textAnchor="middle" fill="white" fontSize="14" fontWeight="bold" fontFamily="sans-serif">?</text>
    </IconBase>
  )
}

export function IconPerson({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-person', from: '#38BDF8', to: '#0284C7' }}>
      <circle cx="28" cy="22" r="7" stroke="white" strokeWidth="2" fill="none" />
      <path d="M14 44 C14 36 20 32 28 32 C36 32 42 36 42 44" stroke="white" strokeWidth="2" fill="none" strokeLinecap="round" />
    </IconBase>
  )
}

export function IconTerminal({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-terminal', from: '#1E2235', mid: '#3D4F6E', to: '#6BB8D4' }}>
      <rect x="12" y="16" width="32" height="24" rx="4" stroke="white" strokeWidth="2" fill="none" />
      <path d="M18 26 L23 29 L18 32" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M25 32 H34" stroke="white" strokeWidth="2" strokeLinecap="round" />
    </IconBase>
  )
}

export function IconShield({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-shield', from: '#6BCB77', to: '#15803D' }}>
      <path d="M28 13 L42 19 V30 C42 37.5 35.5 43.5 28 46 C20.5 43.5 14 37.5 14 30 V19 Z" stroke="white" strokeWidth="2" fill="none" />
      <path d="M21 28 L26 33 L36 23" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
    </IconBase>
  )
}

export function IconSearch({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-search', from: '#60A5FA', to: '#2563EB' }}>
      <circle cx="26" cy="25" r="9" stroke="white" strokeWidth="2.5" fill="none" />
      <path d="M33 32 L41 40" stroke="white" strokeWidth="2.5" strokeLinecap="round" />
    </IconBase>
  )
}

export function IconBrain({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-brain', from: '#C084FC', to: '#7C3AED' }}>
      <ellipse cx="25" cy="27" rx="10" ry="12" stroke="white" strokeWidth="2" fill="none" />
      <ellipse cx="33" cy="27" rx="8" ry="10" stroke="white" strokeWidth="2" fill="none" />
      <path d="M29 18 C29 18 28 15 28 14" stroke="white" strokeWidth="2" strokeLinecap="round" />
    </IconBase>
  )
}

export function IconMail({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-mail', from: '#6BB8D4', to: '#0891B2' }}>
      <rect x="12" y="18" width="32" height="22" rx="3" stroke="white" strokeWidth="2" fill="none" />
      <path d="M12 22 L28 31 L44 22" stroke="white" strokeWidth="2" strokeLinecap="round" />
    </IconBase>
  )
}

export function IconInfo({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-info', from: '#34D399', to: '#059669' }}>
      <circle cx="28" cy="20" r="2.5" fill="white" />
      <path d="M28 26 V38" stroke="white" strokeWidth="3" strokeLinecap="round" />
    </IconBase>
  )
}

export function IconTarget({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-target', from: '#F97316', to: '#C2410C' }}>
      <circle cx="28" cy="28" r="12" stroke="white" strokeWidth="2" fill="none" />
      <circle cx="28" cy="28" r="6" stroke="white" strokeWidth="2" fill="none" />
      <circle cx="28" cy="28" r="2" fill="white" />
    </IconBase>
  )
}

export function IconPackage({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-pkg', from: '#38BDF8', to: '#0EA5E9' }}>
      <rect x="14" y="22" width="28" height="20" rx="2" stroke="white" strokeWidth="2" fill="none" />
      <path d="M14 27 H42" stroke="white" strokeWidth="2" />
      <path d="M22 14 L28 22 L34 14" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M28 27 V42" stroke="white" strokeWidth="2" />
    </IconBase>
  )
}

export function IconClipboard({ size = 56 }: IconProps) {
  return (
    <IconBase size={size} gradient={{ id: 'g-clip', from: '#F472B6', to: '#9D174D' }}>
      <rect x="16" y="16" width="24" height="28" rx="3" stroke="white" strokeWidth="2" fill="none" />
      <path d="M22 12 H34 V18 H22 Z" stroke="white" strokeWidth="2" fill="none" />
      <path d="M20 24 H36" stroke="white" strokeWidth="2" strokeLinecap="round" />
      <path d="M20 29 H32" stroke="white" strokeWidth="2" strokeLinecap="round" />
      <path d="M20 34 H28" stroke="white" strokeWidth="2" strokeLinecap="round" />
    </IconBase>
  )
}
