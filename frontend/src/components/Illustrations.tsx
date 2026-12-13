import { useId } from 'react';
export function KiranaStorefrontIllustration({
  mode = 'normal',
  className = '',
}: {
  mode?: 'normal' | 'flood' | 'electrical';
  className?: string;
}) {
  const id = useId().replace(/:/g, '');
  return (
    <svg
      className={className}
      viewBox="0 0 420 235"
      role="img"
      aria-label="Illustrated neighbourhood kirana shop"
    >
      <defs>
        <linearGradient id={id} x2="0.9" y2="1">
          <stop stopColor="#72c7e8" />
          <stop offset="1" stopColor="#2481af" />
        </linearGradient>
      </defs>
      <g fill="#b4dbe6" opacity=".5">
        <path d="M4 184v-43h24v-24h43v66h21v-87h39v88h170v-64h28v-27h30v90h15v-51h28v52z" />
        <circle cx="329" cy="62" r="21" fill="#fff" />
      </g>
      <ellipse
        cx="210"
        cy="207"
        rx="165"
        ry="15"
        fill="#80b8c8"
        opacity=".28"
      />
      <path d="m84 188 174 17 56-35-168-14z" fill="#7caabd" />
      <path d="m88 185 169 16 53-32v8l-53 34-169-17z" fill="#bad5df" />
      <path d="m97 74 157 13v111L97 183z" fill="#fff8df" />
      <path d="m254 87 47-26v112l-47 25z" fill="#d9c9a5" />
      <path d="m91 70 47-26 168 13-53 31z" fill="#7db9ca" />
      <path d="m92 64 161 13v16L92 80z" fill="#ffdc87" />
      <path d="m253 77 52-28v16l-52 28z" fill="#e6bb69" />
      <path d="m92 64 50-27 163 12-52 28z" fill="#b4d7df" />
      <g transform="matrix(1 .08 0 1 100 56)">
        <rect width="146" height="22" rx="3" fill="#003d67" />
        <text
          x="73"
          y="15"
          fill="#fff7dd"
          textAnchor="middle"
          fontSize="10"
          fontWeight="800"
          letterSpacing="1.4"
        >
          KIRANA &amp; DRY FRUITS
        </text>
      </g>
      <path d="m104 111 141 11v65l-141-12z" fill="#284e60" />
      {[0, 1, 2].map((row) => (
        <g key={row}>
          {Array.from({ length: 9 }, (_, i) => (
            <g
              key={i}
              transform={`translate(${109 + i * 9} ${122 + row * 12 + i * 0.75})`}
            >
              <rect
                width="6.5"
                height={7 + (i % 3)}
                rx="1.4"
                fill={
                  ['#f3bb57', '#d87d52', '#c3d5a0', '#9bcadd'][
                    (row * 3 + i) % 4
                  ]
                }
              />
              <path d="M1 3h4" stroke="#fff" opacity=".65" />
            </g>
          ))}
          <path
            d={`m106 ${133 + row * 12} 84 7`}
            stroke="#caac78"
            strokeWidth="3"
          />
        </g>
      ))}
      <path d="m199 126 38 3v54l-38-3z" fill="#9ccbd1" />
      <path d="m204 131 11 1v33l-11-1z" fill="#c8eff3" />
      <path d="m219 133 12 1v33l-12-1z" fill="#c8eff3" />
      <path d="m96 82 158 13 11 30-183-16z" fill={`url(#${id})`} />
      {Array.from({ length: 8 }, (_, i) => (
        <g key={i}>
          <path
            d={`m${96 + i * 20} ${82 + i * 1.6} 10 .8 ${-9 + i * 2.3} 26 -12 -1z`}
            fill="#f5fbfa"
          />
          <path
            d={`m${82 + i * 23} ${108 + i * 1.95} 12 1v5q-6 6-12-1z`}
            fill="#e6f4f3"
          />
          <path
            d={`m${94 + i * 23} ${109 + i * 1.95} 11 1v5q-5 6-11-1z`}
            fill="#197aaa"
          />
        </g>
      ))}
      <path d="m101 164 91 8v14l-91-8z" fill="#b07e4c" />
      <path d="m99 163 93 8 5-4-92-7z" fill="#dab276" />
      {[0, 1, 2].map((i) => (
        <g key={i} transform={`translate(${111 + i * 25} ${162 + i * 2})`}>
          {[0, 1, 2, 3, 4].map((j) => (
            <circle
              key={j}
              cx={j * 4}
              cy={-Math.sin(j) * 2}
              r="4"
              fill={['#91aa62', '#e9a146', '#d46c45'][i]}
            />
          ))}
        </g>
      ))}
      <path d="m265 110 24-13v37l-24 13z" fill="#70969e" />
      <path d="m268 113 18-10v24l-18 10z" fill="#bddde0" />
      <path d="m288 165 17-9 13 5-17 10z" fill="#c99c61" />
      <path d="m288 165 13 6v15l-13-5z" fill="#af804d" />
      <path d="m301 171 17-10v15l-17 10z" fill="#ddb883" />
      <path d="m59 176 20 2-4 21-12-1z" fill="#d28c60" />
      <g fill="#548e80">
        <ellipse
          cx="62"
          cy="160"
          rx="6"
          ry="19"
          transform="rotate(-24 62 160)"
        />
        <ellipse
          cx="74"
          cy="160"
          rx="6"
          ry="21"
          transform="rotate(21 74 160)"
        />
        <ellipse cx="69" cy="151" rx="5" ry="24" />
      </g>
      {mode === 'flood' && (
        <g className="animate-water">
          <path
            d="M30 192q40-8 90 1t95 2t108-1l18 11q-46 13-115 8t-148-4z"
            fill="#29abdb"
            opacity=".55"
          />
          {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => (
            <path
              key={i}
              d={`m${60 + i * 37} ${35 + (i % 3) * 16} -6 10`}
              stroke="#66afcd"
              strokeWidth="2"
            />
          ))}
        </g>
      )}
      {mode === 'electrical' && (
        <path d="m324 93-15 24h11l-6 16 23-28h-13l8-12z" fill="#d28328" />
      )}
    </svg>
  );
}

export function SoundboxDeviceIllustration({
  className = 'h-12 w-12',
}: {
  className?: string;
}) {
  return (
    <svg
      viewBox="0 0 64 64"
      className={className}
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <rect x="14" y="8" width="36" height="48" rx="8" fill="#002970" />
      <rect x="18" y="12" width="28" height="22" rx="4" fill="#007BC4" />
      <circle cx="26" cy="20" r="1.8" fill="#E8F7FF" />
      <circle cx="32" cy="20" r="1.8" fill="#E8F7FF" />
      <circle cx="38" cy="20" r="1.8" fill="#E8F7FF" />
      <circle cx="26" cy="26" r="1.8" fill="#E8F7FF" />
      <circle cx="32" cy="26" r="1.8" fill="#E8F7FF" />
      <circle cx="38" cy="26" r="1.8" fill="#E8F7FF" />
      <rect x="20" y="39" width="24" height="10" rx="3" fill="#00BAF2" />
    </svg>
  );
}
