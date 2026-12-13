import { useEffect, useState } from 'react';

export function OriginalEvidence({ url, name }: { url: string; name: string }) {
  const [view, setView] = useState<{
    src: string;
    type: string;
    text: string;
  } | null>(null);
  const [error, setError] = useState('');
  useEffect(() => {
    let current = true;
    let src = '';
    setView(null);
    setError('');
    async function load() {
      const res = await fetch(url, { cache: 'no-store' });
      if (!res.ok)
        throw new Error(
          'Original evidence unavailable (HTTP ' + res.status + ').',
        );
      const file = await res.blob();
      const text = file.type.startsWith('text/') ? await file.text() : '';
      if (!current) return;
      src = URL.createObjectURL(file);
      setView({ src, type: file.type, text });
    }
    void load().catch((e) => {
      if (current) setError(e.message);
    });
    return () => {
      current = false;
      if (src) URL.revokeObjectURL(src);
    };
  }, [url]);
  if (error) return <p role="alert">{error}</p>;
  if (!view) return <p>Loading original evidence…</p>;
  return (
    <figure className="original-preview">
      {view.type.startsWith('image/') ? (
        <img src={view.src} alt={name} />
      ) : view.type === 'application/pdf' ? (
        <object data={view.src} type="application/pdf" aria-label={name}>
          <p>Use the download to view this PDF.</p>
        </object>
      ) : (
        <pre>{view.text}</pre>
      )}
      <figcaption>
        <span>{name}</span>
        <a href={view.src} download={name}>
          Download original
        </a>
      </figcaption>
    </figure>
  );
}
