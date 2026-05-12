interface HaruProps {
  mood?: 'happy' | 'serious' | 'explain' | 'wink' | 'shy'
  size?: number
  className?: string
}

export default function HaruCharacter({ mood = 'happy', size = 120, className = '' }: HaruProps) {
  const eyes = {
    happy: (
      <>
        <path d="M38 54 Q44 60 50 54" stroke="#E8EAED" strokeWidth="3" fill="none" strokeLinecap="round" />
        <path d="M74 54 Q80 60 86 54" stroke="#E8EAED" strokeWidth="3" fill="none" strokeLinecap="round" />
      </>
    ),
    serious: (
      <>
        <circle cx="44" cy="57" r="3" fill="#E8EAED" />
        <circle cx="80" cy="57" r="3" fill="#E8EAED" />
      </>
    ),
    explain: (
      <>
        <circle cx="44" cy="56" r="5" fill="#E8EAED" />
        <circle cx="80" cy="56" r="5" fill="#E8EAED" />
      </>
    ),
    wink: (
      <>
        <path d="M38 54 Q44 60 50 54" stroke="#E8EAED" strokeWidth="3" fill="none" strokeLinecap="round" />
        <circle cx="80" cy="57" r="3.5" fill="#E8EAED" />
      </>
    ),
    shy: (
      <>
        <line x1="38" y1="57" x2="50" y2="57" stroke="#E8EAED" strokeWidth="2.5" strokeLinecap="round" />
        <line x1="74" y1="57" x2="86" y2="57" stroke="#E8EAED" strokeWidth="2.5" strokeLinecap="round" />
      </>
    ),
  }

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 124 124"
      fill="none"
      className={`haru-float ${className}`}
      aria-hidden="true"
      style={{
        animation: 'haruFloat 3s ease-in-out infinite',
      }}
    >
      <style>{`
        @keyframes haruFloat {
          0%, 100% { transform: translateY(0px); }
          50% { transform: translateY(-8px); }
        }
      `}</style>
      <ellipse cx="62" cy="66" rx="46" ry="50" fill="#1E2235" />
      <ellipse cx="62" cy="58" rx="50" ry="52" fill="#1E2235" />
      <ellipse cx="62" cy="55" rx="48" ry="50" fill="#1E2235" />
      <path
        d="M14 55 C12 30 30 10 55 8 C75 6 95 16 105 35 C115 52 112 72 100 84 C88 96 68 104 50 100 C30 96 16 78 14 55Z"
        fill="#1E2235"
      />
      {eyes[mood]}
    </svg>
  )
}
