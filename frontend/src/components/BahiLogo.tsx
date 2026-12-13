interface LogoProps {
  variant?: 'full' | 'icon' | 'mono' | 'compact';
  className?: string;
}

export function BahiLogo({ variant = 'full', className = '' }: LogoProps) {
  return <span className={`brand brand-${variant} ${className}`}>
    <img src="/bahi-mark.svg" alt={variant === 'icon' ? 'DukaanTrace' : ''}/>
    {variant !== 'icon' && <span>DukaanTrace</span>}
  </span>;
}
